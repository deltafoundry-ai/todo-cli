import argparse
import asyncio
import errno
import os
import subprocess
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

import todo
from todo import cli
from todo.cli import format_tasks, iso_datetime, main, parse_arguments
from todo.models import Task
from todo.storage import TaskStore

NOW = datetime.now(timezone.utc)


@pytest.fixture
def fixed_zone(monkeypatch):
    monkeypatch.setenv("TZ", "Etc/GMT-2")
    time.tzset()
    yield
    monkeypatch.undo()
    time.tzset()


@pytest.fixture
def utc_zone(monkeypatch):
    monkeypatch.setenv("TZ", "UTC")
    time.tzset()
    yield
    monkeypatch.undo()
    time.tzset()


@pytest.fixture
def db(tmp_path):
    return str(tmp_path / "t.db")


def _task(id_, title, due=None, done=False):
    return Task(id=id_, title=title, done=done, created_at=NOW, due_at=due)


def _seed(db, title, due=None, done=False):
    async def go():
        async with TaskStore(db) as store:
            task = await store.add(title, due)
            if done:
                await store.mark_done(task.id)

    asyncio.run(go())


# 17
def test_invalid_due_text(db, capsys):
    with pytest.raises(SystemExit) as info:
        main(["--db", db, "add", "x", "--due", "next tuesday"])
    assert info.value.code == 2
    assert capsys.readouterr().err.endswith(
        "invalid ISO-8601 datetime: 'next tuesday' "
        "(example: 2030-01-31T17:00 or 2030-01-31T17:00:00+02:00)\n"
    )


# 18
@pytest.mark.parametrize("command", ["done", "rm"])
def test_missing_id(db, capsys, command):
    assert main(["--db", db, command, "7"]) == 1
    captured = capsys.readouterr()
    assert captured.err == "todo: error: no task with id 7\n"
    assert captured.out == ""


# 19
@pytest.mark.parametrize("title", ["", "   "])
def test_blank_title(db, capsys, title):
    assert main(["--db", db, "add", title]) == 1
    assert capsys.readouterr().err == "todo: error: title must not be empty\n"
    assert main(["--db", db, "list"]) == 0
    assert capsys.readouterr().out == "No tasks.\n"


# 20
def test_unusable_database(tmp_path, capsys):
    path = str(tmp_path / "nope" / "x.db")
    assert main(["--db", path, "list"]) == 1
    err = capsys.readouterr().err
    assert err.startswith(f"todo: error: cannot use database {path!r}: ")
    assert "Traceback" not in err
    assert err.count("\n") == 1


# 21
def test_lifecycle(db, capsys):
    steps = [
        (["add", "write tests"], "Added task 1: write tests"),
        (["done", "1"], "Completed task 1: write tests"),
    ]
    for argv, expected in steps:
        assert main(["--db", db, *argv]) == 0
        assert capsys.readouterr().out == expected + "\n"
    assert main(["--db", db, "list"]) == 0
    row = capsys.readouterr().out.splitlines()[1]
    assert row.split("  ")[1] == "x"
    assert main(["--db", db, "rm", "1"]) == 0
    assert capsys.readouterr().out == "Removed task 1\n"
    assert main(["--db", db, "list"]) == 0
    assert capsys.readouterr().out == "No tasks.\n"


# 22
def test_example_table_utc(utc_zone):
    due = datetime(2030, 1, 31, 17, 0, tzinfo=timezone.utc)
    tasks = [_task(1, "Write report", due), _task(2, "Buy milk")]
    assert format_tasks(tasks) == (
        "ID  S  DUE               TITLE\n"
        " 1     2030-01-31 17:00  Write report\n"
        " 2     -                 Buy milk"
    )


# 23
def test_due_shown_in_local_time(db, capsys, fixed_zone):
    assert main(["--db", db, "add", "t", "--due", "2030-01-31T17:00:00Z"]) == 0
    capsys.readouterr()
    assert main(["--db", db, "list"]) == 0
    assert "2030-01-31 19:00" in capsys.readouterr().out.splitlines()[1]


# 24
def test_overdue_listing(db, capsys, fixed_zone):
    past = NOW - timedelta(days=1)
    future = NOW + timedelta(days=1)
    _seed(db, "past", past)
    _seed(db, "future", future)
    _seed(db, "donepast", past, done=True)
    _seed(db, "undated")
    assert main(["--db", db, "list", "--overdue"]) == 0
    lines = capsys.readouterr().out.splitlines()
    assert len(lines) == 2
    assert lines[1].endswith("past")
    assert main(["--db", db, "list"]) == 0
    lines = capsys.readouterr().out.splitlines()
    s_col = lines[0].index("S")
    title_col = lines[0].index("TITLE")
    status = {line[title_col:]: line[s_col] for line in lines[1:]}
    assert status == {"past": "!", "future": " ", "donepast": "x", "undated": " "}


# 25
def test_id_alignment():
    assert (
        format_tasks([_task(7, "a"), _task(100, "b")])
        == " ID  S  DUE  TITLE\n  7     -    a\n100     -    b"
    )


# 26
@pytest.mark.parametrize(
    "value", ["2030-01-01T10:00:00+02:00", "2030-01-01T10:00:00Z", "2030-01-01"]
)
def test_due_formats_accepted(db, value):
    assert main(["--db", db, "add", "x", "--due", value]) == 0


# 27
def test_missing_command(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    with pytest.raises(SystemExit) as info:
        main([])
    assert info.value.code == 2
    assert "the following arguments are required: COMMAND" in capsys.readouterr().err


# 28
def test_default_db_in_cwd(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    assert main(["add", "here"]) == 0
    assert (tmp_path / "todo.db").exists()


# 29
def test_python_dash_m(tmp_path):
    result = subprocess.run(
        [sys.executable, "-m", "todo", "--db", str(tmp_path / "s.db"), "add", "hi"],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        timeout=10,
    )
    assert result.returncode == 0, result.stderr
    assert result.stdout == "Added task 1: hi\n"


# 30
@pytest.mark.parametrize(
    "exc",
    [
        KeyError("k"),
        PermissionError(errno.EACCES, "denied"),
        BrokenPipeError(errno.EPIPE, "pipe"),
    ],
)
def test_unexpected_exceptions_propagate(db, monkeypatch, exc):
    async def boom(self, *a, **k):
        raise exc

    monkeypatch.setattr(TaskStore, "list", boom)
    with pytest.raises(type(exc)) as info:
        main(["--db", db, "list"])
    assert info.value is exc


def test_output_oserror_propagates(db, tmp_path, monkeypatch):
    with open(tmp_path / "sink", "w") as sink:

        class Broken:
            def write(self, text):
                raise OSError(errno.ENOSPC, "No space left on device")

            def flush(self):
                pass

            def fileno(self):
                return sink.fileno()

        monkeypatch.setattr(sys, "stdout", Broken())
        with pytest.raises(OSError) as info:
            main(["--db", db, "list"])
    assert info.value.errno == errno.ENOSPC


# 31
def test_help_output(monkeypatch, capsys):
    monkeypatch.setenv("COLUMNS", "200")
    with pytest.raises(SystemExit) as info:
        parse_arguments(["--help"])
    assert info.value.code == 0
    out = capsys.readouterr().out
    for text in [
        "usage: todo ",
        "--db PATH",
        "A small to-do list.",
        "SQLite database file (default: todo.db in the current directory)",
        "add a task",
        "list tasks",
        "mark a task as done",
        "remove a task",
    ]:
        assert text in out

    with pytest.raises(SystemExit):
        parse_arguments(["add", "--help"])
    out = capsys.readouterr().out
    for text in [
        "--due DATETIME",
        "task title",
        "due time, ISO-8601 (times without a UTC offset are local time)",
    ]:
        assert text in out

    with pytest.raises(SystemExit):
        parse_arguments(["list", "--help"])
    assert "only tasks that are not done and past due" in capsys.readouterr().out


# 32
@pytest.mark.parametrize(
    "argv",
    [
        ["done", "99999999999999999999"],
        ["rm", "9223372036854775808"],
        ["rm", "-9223372036854775809"],
        ["done", "9223372036854775807"],
    ],
)
def test_id_out_of_range(db, capsys, argv):
    assert main(["--db", db, *argv]) == 1
    err = capsys.readouterr().err
    assert err == f"todo: error: no task with id {argv[1]}\n"
    assert "Traceback" not in err


def test_id_guard_skips_store(monkeypatch):
    def fail(*a, **k):
        raise AssertionError("store opened")

    monkeypatch.setattr(cli, "TaskStore", fail)
    args = argparse.Namespace(command="rm", id=2**63, db="unused")
    with pytest.raises(cli.CliError):
        asyncio.run(cli.run(args))


# 33
@pytest.mark.parametrize("value", ["0001-01-01T00:30", "9999-12-31T23:30:00-01:00"])
def test_due_out_of_range(db, capsys, fixed_zone, value):
    with pytest.raises(SystemExit) as info:
        main(["--db", db, "add", "x", "--due", value])
    assert info.value.code == 2
    err = capsys.readouterr().err
    assert f"due time out of range: {value!r}" in err
    assert "title must not be empty" not in err
    assert main(["--db", db, "list"]) == 0
    assert capsys.readouterr().out == "No tasks.\n"


def test_iso_datetime_returns_parsed():
    assert iso_datetime("2030-01-01T10:00:00Z") == datetime(
        2030, 1, 1, 10, tzinfo=timezone.utc
    )


# 34
def test_closed_stdout_pipe(tmp_path):
    read_fd, write_fd = os.pipe()
    os.close(read_fd)
    try:
        result = subprocess.run(
            [sys.executable, "-m", "todo", "--db", str(tmp_path / "p.db"), "list"],
            cwd=tmp_path,
            stdout=write_fd,
            stderr=subprocess.PIPE,
            text=True,
            timeout=10,
        )
    finally:
        os.close(write_fd)
    assert result.returncode == 1
    assert result.stderr == ""


def test_package_layout():
    files = {p.name for p in Path(todo.__file__).parent.iterdir() if p.is_file()}
    assert files == {"__init__.py", "__main__.py", "cli.py", "models.py", "storage.py"}
