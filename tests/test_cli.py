import asyncio
import os
import subprocess
import sys
import time
from datetime import datetime, timedelta, timezone

import pytest

from todo import cli
from todo.cli import format_tasks, main, parse_arguments
from todo.models import Task
from todo.storage import TaskStore


def _set_tz(monkeypatch, name):
    monkeypatch.setenv("TZ", name)
    time.tzset()


@pytest.fixture
def utc_zone(monkeypatch):
    _set_tz(monkeypatch, "UTC")
    yield
    monkeypatch.undo()
    time.tzset()


@pytest.fixture
def gmt_plus_2(monkeypatch):
    _set_tz(monkeypatch, "Etc/GMT-2")
    yield
    monkeypatch.undo()
    time.tzset()


@pytest.fixture
def db(tmp_path):
    return str(tmp_path / "t.db")


def seed(db, *items):
    """items: (title, due_at, done)."""

    async def go():
        async with TaskStore(db) as s:
            for title, due, done in items:
                t = await s.add(title, due)
                if done:
                    await s.mark_done(t.id)

    asyncio.run(go())


def test_due_error_exits_2(db, capsys):
    with pytest.raises(SystemExit) as ei:
        main(["--db", db, "add", "x", "--due", "next tuesday"])
    assert ei.value.code == 2
    assert "invalid ISO-8601 datetime: 'next tuesday'" in capsys.readouterr().err


@pytest.mark.parametrize("cmd", ["done", "rm"])
def test_missing_id(db, capsys, cmd):
    assert main(["--db", db, cmd, "7"]) == 1
    cap = capsys.readouterr()
    assert cap.err == "todo: error: no task with id 7\n"
    assert cap.out == ""


@pytest.mark.parametrize("title", ["", "   "])
def test_blank_title(db, capsys, title):
    assert main(["--db", db, "add", title]) == 1
    assert capsys.readouterr().err == "todo: error: title must not be empty\n"
    assert main(["--db", db, "list"]) == 0
    assert capsys.readouterr().out == "No tasks.\n"


def test_unusable_database(tmp_path, capsys):
    path = str(tmp_path / "nope" / "x.db")
    assert main(["--db", path, "list"]) == 1
    err = capsys.readouterr().err
    assert err.startswith("todo: error: cannot use database ")
    assert repr(path) in err
    assert "Traceback" not in err


def test_full_lifecycle(db, capsys):
    assert main(["--db", db, "add", "write tests"]) == 0
    assert capsys.readouterr().out == "Added task 1: write tests\n"
    assert main(["--db", db, "done", "1"]) == 0
    assert capsys.readouterr().out == "Completed task 1: write tests\n"
    assert main(["--db", db, "list"]) == 0
    lines = capsys.readouterr().out.splitlines()
    assert lines[1].split("  ")[1] == "x"
    assert main(["--db", db, "rm", "1"]) == 0
    assert capsys.readouterr().out == "Removed task 1\n"
    assert main(["--db", db, "list"]) == 0
    assert capsys.readouterr().out == "No tasks.\n"


def test_table_example_utc(db, capsys, utc_zone):
    seed(
        db,
        ("Write report", datetime(2030, 1, 31, 17, 0, tzinfo=timezone.utc), False),
        ("Buy milk", None, False),
    )
    assert main(["--db", db, "list"]) == 0
    assert capsys.readouterr().out == (
        "ID  S  DUE               TITLE\n"
        " 1     2030-01-31 17:00  Write report\n"
        " 2     -                 Buy milk\n"
    )


def test_due_shown_in_local_zone(db, capsys, gmt_plus_2):
    seed(db, ("t", datetime(2030, 1, 31, 17, 0, tzinfo=timezone.utc), False))
    assert main(["--db", db, "list"]) == 0
    assert "2030-01-31 19:00" in capsys.readouterr().out


def test_status_and_overdue_filter(db, capsys):
    now = datetime.now(timezone.utc)
    seed(
        db,
        ("past", now - timedelta(days=1), False),
        ("future", now + timedelta(days=1), False),
        ("donepast", now - timedelta(days=1), True),
        ("undated", None, False),
    )
    assert main(["--db", db, "list", "--overdue"]) == 0
    out = capsys.readouterr().out
    assert "past" in out and "future" not in out and "donepast" not in out
    assert "undated" not in out
    assert main(["--db", db, "list"]) == 0
    # ids are one digit, so the S cell sits at column 4 (ID width 2 + two spaces).
    rows = {line.rsplit("  ", 1)[-1]: line[4] for line in capsys.readouterr().out.splitlines()[1:]}
    assert rows == {"past": "!", "future": " ", "donepast": "x", "undated": " "}


def test_format_tasks_widths_and_empty():
    now = datetime.now(timezone.utc)
    tasks = [Task(id=7, title="a", created_at=now), Task(id=100, title="b", created_at=now)]
    assert format_tasks(tasks) == " ID  S  DUE  TITLE\n  7     -    a\n100     -    b"
    assert format_tasks([]) == "No tasks."


@pytest.mark.parametrize(
    "due", ["2030-01-01T10:00:00+02:00", "2030-01-01T10:00:00Z", "2030-01-01"]
)
def test_due_accepted(db, due):
    assert main(["--db", db, "add", "x", "--due", due]) == 0


def test_no_command_exits_2():
    with pytest.raises(SystemExit) as ei:
        main([])
    assert ei.value.code == 2


def test_default_db_in_cwd(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    assert main(["add", "here"]) == 0
    assert (tmp_path / "todo.db").exists()


def test_python_dash_m(tmp_path):
    env = {k: v for k, v in os.environ.items() if k != "PYTHONPATH"}
    proc = subprocess.run(
        [sys.executable, "-m", "todo", "--db", str(tmp_path / "s.db"), "add", "hi"],
        cwd=tmp_path,
        env=env,
        capture_output=True,
        text=True,
        timeout=10,
    )
    assert proc.returncode == 0, proc.stderr
    assert proc.stdout == "Added task 1: hi\n"


def test_unexpected_error_propagates(db, monkeypatch):
    async def boom(self, *a, **k):
        raise KeyError("x")

    monkeypatch.setattr(TaskStore, "list", boom)
    with pytest.raises(KeyError):
        main(["--db", db, "list"])


def test_single_writer_style_cli_uses_run_result(monkeypatch, capsys):
    async def fake_run(args):
        return "SENTINEL"

    monkeypatch.setattr(cli, "run", fake_run)
    assert main(["list"]) == 0
    assert capsys.readouterr().out == "SENTINEL\n"


def test_help_texts(monkeypatch, capsys):
    monkeypatch.setenv("COLUMNS", "200")

    def helptext(argv):
        with pytest.raises(SystemExit) as ei:
            parse_arguments(argv)
        assert ei.value.code == 0
        return capsys.readouterr().out

    top = helptext(["--help"])
    for s in (
        "A small to-do list.",
        "SQLite database file (default: todo.db in the current directory)",
        "add a task",
        "list tasks",
        "mark a task as done",
        "remove a task",
    ):
        assert s in top
    add = helptext(["add", "--help"])
    assert "task title" in add
    assert "due time, ISO-8601 (times without a UTC offset are local time)" in add
    assert "only tasks that are not done and past due" in helptext(["list", "--help"])
