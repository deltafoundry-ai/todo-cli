import argparse
import errno
import os
import subprocess
import sys
import time
from datetime import datetime, timedelta, timezone

import pytest

from todo.cli import CliError, format_tasks, iso_datetime, main, parse_arguments
from todo.models import Task
from todo.storage import TaskStore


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


def run_main(db, *argv):
    return main(["--db", db, *argv])


def test_17_invalid_due_text(db, capsys):
    with pytest.raises(SystemExit) as exc:
        run_main(db, "add", "x", "--due", "next tuesday")
    assert exc.value.code == 2
    err = capsys.readouterr().err
    assert err.endswith(
        "invalid ISO-8601 datetime: 'next tuesday' "
        "(example: 2030-01-31T17:00 or 2030-01-31T17:00:00+02:00)\n"
    )


def test_18_unknown_id(db, capsys):
    for cmd in ("done", "rm"):
        assert run_main(db, cmd, "7") == 1
        captured = capsys.readouterr()
        assert captured.err == "todo: error: no task with id 7\n"
        assert captured.out == ""


def test_19_empty_title(db, capsys):
    for title in ("", "   "):
        assert run_main(db, "add", title) == 1
        captured = capsys.readouterr()
        assert captured.err == "todo: error: title must not be empty\n"
    assert run_main(db, "list") == 0
    assert capsys.readouterr().out == "No tasks.\n"


def test_20_unusable_database(tmp_path, capsys):
    path = str(tmp_path / "nope" / "x.db")
    assert main(["--db", path, "list"]) == 1
    err = capsys.readouterr().err
    assert err.startswith(f"todo: error: cannot use database {path!r}: ")
    assert "Traceback" not in err


def test_21_lifecycle(db, capsys):
    assert run_main(db, "add", "write tests") == 0
    assert capsys.readouterr().out == "Added task 1: write tests\n"
    assert run_main(db, "done", "1") == 0
    assert capsys.readouterr().out == "Completed task 1: write tests\n"
    assert run_main(db, "list") == 0
    lines = capsys.readouterr().out.splitlines()
    assert lines[1] == " 1  x  -    write tests"
    assert run_main(db, "rm", "1") == 0
    assert capsys.readouterr().out == "Removed task 1\n"
    assert run_main(db, "list") == 0
    assert capsys.readouterr().out == "No tasks.\n"


def test_22_example_table_in_utc(db, capsys, utc_zone):
    assert run_main(db, "add", "Write report", "--due", "2030-01-31T17:00") == 0
    assert run_main(db, "add", "Buy milk") == 0
    capsys.readouterr()
    assert run_main(db, "list") == 0
    assert capsys.readouterr().out == (
        "ID  S  DUE               TITLE\n"
        " 1     2030-01-31 17:00  Write report\n"
        " 2     -                 Buy milk\n"
    )


def test_23_due_shown_in_local_zone(db, capsys, fixed_zone):
    assert run_main(db, "add", "t", "--due", "2030-01-31T17:00:00Z") == 0
    capsys.readouterr()
    assert run_main(db, "list") == 0
    out = capsys.readouterr().out
    assert "2030-01-31 19:00" in out.splitlines()[1]


def test_24_status_markers_and_overdue_filter(db, capsys, fixed_zone):
    for title, due in (
        ("past", "2000-01-01T00:00:00Z"),
        ("future", "2999-01-01T00:00:00Z"),
        ("pastdone", "2000-01-02T00:00:00Z"),
        ("undated", None),
    ):
        argv = ["add", title] + (["--due", due] if due else [])
        assert run_main(db, *argv) == 0
    assert run_main(db, "done", "3") == 0
    capsys.readouterr()

    assert run_main(db, "list", "--overdue") == 0
    lines = capsys.readouterr().out.splitlines()
    assert len(lines) == 2 and lines[1].endswith("past") and "pastdone" not in lines[1]

    assert run_main(db, "list") == 0
    lines = capsys.readouterr().out.splitlines()[1:]
    # ID cell is 2 wide ("ID"), then two spaces, then the one-character S cell.
    status = {line.rsplit("  ", 1)[-1].strip(): line[4] for line in lines}
    assert status == {"past": "!", "future": " ", "pastdone": "x", "undated": " "}


def test_25_format_tasks_alignment():
    now = datetime.now(timezone.utc)
    tasks = [Task(id=7, title="a", created_at=now), Task(id=100, title="b", created_at=now)]
    assert format_tasks(tasks) == " ID  S  DUE  TITLE\n  7     -    a\n100     -    b"
    assert format_tasks([]) == "No tasks."


def test_26_due_accepts_boundaries(db, capsys, fixed_zone):
    for value in (
        "2030-01-01T10:00:00+02:00",
        "2030-01-01T10:00:00Z",
        "2030-01-01",
        "9999-12-30T23:59:59Z",
        "0001-01-02T00:00:00Z",
    ):
        assert run_main(db, "add", "x", "--due", value) == 0, value
    assert run_main(db, "list") == 0
    capsys.readouterr()
    aware = iso_datetime("2030-01-01T12:00:00+02:00")
    assert aware.utcoffset() == timedelta(hours=2)
    assert iso_datetime("2030-01-01T12:00").tzinfo is None


def test_27_missing_command(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    with pytest.raises(SystemExit) as exc:
        main([])
    assert exc.value.code == 2
    assert "the following arguments are required: COMMAND" in capsys.readouterr().err
    assert not (tmp_path / "todo.db").exists()


def test_28_default_db_in_cwd(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    assert main(["add", "here"]) == 0
    assert (tmp_path / "todo.db").exists()


def test_29_subprocess_add(tmp_path):
    path = tmp_path / "s.db"
    proc = subprocess.run(
        [sys.executable, "-m", "todo", "--db", str(path), "add", "hi"],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        timeout=10,
    )
    assert proc.returncode == 0, proc.stderr
    assert proc.stdout == "Added task 1: hi\n"


@pytest.mark.parametrize(
    "exc",
    [
        KeyError("k"),
        PermissionError(errno.EACCES, "denied"),
        BrokenPipeError(errno.EPIPE, "pipe"),
    ],
)
def test_30_other_exceptions_propagate(db, monkeypatch, exc):
    async def boom(self, *a, **k):
        raise exc

    monkeypatch.setattr(TaskStore, "list", boom)
    with pytest.raises(type(exc)) as info:
        run_main(db, "list")
    assert info.value is exc


def test_30_enospc_from_print_propagates(db, tmp_path, monkeypatch):
    with open(tmp_path / "fd.txt", "w") as fh:

        class Full:
            def write(self, text):
                raise OSError(errno.ENOSPC, "No space left on device")

            def flush(self):
                pass

            def fileno(self):
                return fh.fileno()

        monkeypatch.setattr(sys, "stdout", Full())
        with pytest.raises(OSError) as info:
            run_main(db, "list")
    assert info.value.errno == errno.ENOSPC


def test_31_help_output(monkeypatch, capsys):
    monkeypatch.setenv("COLUMNS", "200")
    with pytest.raises(SystemExit) as exc:
        parse_arguments(["--help"])
    assert exc.value.code == 0
    out = capsys.readouterr().out
    for text in (
        "usage: todo ",
        "--db PATH",
        "A small to-do list.",
        "SQLite database file (default: todo.db in the current directory)",
        "add a task",
        "list tasks",
        "mark a task as done",
        "remove a task",
    ):
        assert text in out

    with pytest.raises(SystemExit) as exc:
        parse_arguments(["add", "--help"])
    assert exc.value.code == 0
    out = capsys.readouterr().out
    for text in (
        "--due DATETIME",
        "task title",
        "due time, ISO-8601 (times without a UTC offset are local time)",
    ):
        assert text in out

    with pytest.raises(SystemExit) as exc:
        parse_arguments(["list", "--help"])
    assert exc.value.code == 0
    assert "only tasks that are not done and past due" in capsys.readouterr().out


@pytest.mark.parametrize(
    ("cmd", "value"),
    [
        ("done", "99999999999999999999"),
        ("rm", "9223372036854775808"),
        ("rm", "-9223372036854775809"),
        ("done", "9223372036854775807"),
    ],
)
def test_32_out_of_range_ids(db, capsys, cmd, value):
    assert run_main(db, cmd, value) == 1
    err = capsys.readouterr().err
    assert err == f"todo: error: no task with id {value}\n"
    assert "Traceback" not in err


@pytest.mark.parametrize(
    "value",
    [
        "0001-01-01T00:30",
        "9999-12-31T23:30:00-01:00",
        "9999-12-31T00:00:00Z",
        "0001-01-01T23:59:59Z",
        "0001-01-02T01:00",
    ],
)
def test_33_due_out_of_range(db, capsys, fixed_zone, value):
    with pytest.raises(SystemExit) as exc:
        run_main(db, "add", "x", "--due", value)
    assert exc.value.code == 2
    err = capsys.readouterr().err
    assert f"due time out of range: {value!r}" in err
    assert "title must not be empty" not in err
    assert run_main(db, "list") == 0
    assert capsys.readouterr().out == "No tasks.\n"


def test_34_broken_pipe_exits_one_silently(tmp_path):
    read_fd, write_fd = os.pipe()
    os.close(read_fd)
    try:
        proc = subprocess.run(
            [sys.executable, "-m", "todo", "--db", str(tmp_path / "p.db"), "list"],
            cwd=tmp_path,
            stdout=write_fd,
            stderr=subprocess.PIPE,
            text=True,
            timeout=10,
        )
    finally:
        os.close(write_fd)
    assert proc.returncode == 1
    assert proc.stderr == ""


def test_helpers_direct():
    assert isinstance(CliError("x"), Exception)
    with pytest.raises(argparse.ArgumentTypeError):
        iso_datetime("nonsense")


def test_package_modules():
    import todo

    names = {p.name for p in __import__("pathlib").Path(todo.__file__).parent.glob("*.py")}
    assert names == {"__init__.py", "__main__.py", "cli.py", "models.py", "storage.py"}
