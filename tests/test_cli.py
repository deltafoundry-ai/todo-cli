import argparse
import errno
import os
import subprocess
import sys
import time
from datetime import datetime, timedelta, timezone

import pytest

from todo import cli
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


def listed(db, capsys, *extra):
    capsys.readouterr()
    assert main(["--db", db, "list", *extra]) == 0
    return capsys.readouterr().out


def test_17_invalid_iso_datetime(db, capsys):
    with pytest.raises(SystemExit) as info:
        main(["--db", db, "add", "x", "--due", "next tuesday"])
    assert info.value.code == 2
    assert capsys.readouterr().err.endswith(
        "invalid ISO-8601 datetime: 'next tuesday' "
        "(example: 2030-01-31T17:00 or 2030-01-31T17:00:00+02:00)\n"
    )


def test_18_missing_task_id(db, capsys):
    assert issubclass(CliError, Exception) and CliError.__bases__ == (Exception,)
    for cmd in ("done", "rm"):
        assert main(["--db", db, cmd, "7"]) == 1
        captured = capsys.readouterr()
        assert captured.err == "todo: error: no task with id 7\n"
        assert captured.out == ""


def test_19_blank_title(db, capsys):
    for title in ("", "   "):
        assert main(["--db", db, "add", title]) == 1
        captured = capsys.readouterr()
        assert captured.err == "todo: error: title must not be empty\n"
        assert captured.out == ""
    assert listed(db, capsys) == "No tasks.\n"


def test_20_inaccessible_database(tmp_path, capsys):
    path = str(tmp_path / "nope" / "x.db")
    assert main(["--db", path, "list"]) == 1
    err = capsys.readouterr().err
    assert err.startswith(f"todo: error: cannot use database {path!r}: ")
    assert err.endswith("\n") and err.count("\n") == 1
    assert "Traceback" not in err


def test_21_lifecycle(db, capsys):
    assert main(["--db", db, "add", "write tests"]) == 0
    assert capsys.readouterr().out == "Added task 1: write tests\n"
    assert main(["--db", db, "done", "1"]) == 0
    assert capsys.readouterr().out == "Completed task 1: write tests\n"
    row = listed(db, capsys).splitlines()[1]
    assert row.split("  ")[1] == "x"
    assert main(["--db", db, "rm", "1"]) == 0
    assert capsys.readouterr().out == "Removed task 1\n"
    assert listed(db, capsys) == "No tasks.\n"


def test_22_table_in_utc(db, capsys, utc_zone):
    assert main(["--db", db, "add", "Write report", "--due", "2030-01-31T17:00"]) == 0
    assert main(["--db", db, "add", "Buy milk"]) == 0
    capsys.readouterr()
    assert main(["--db", db, "list"]) == 0
    assert capsys.readouterr().out == (
        "ID  S  DUE               TITLE\n"
        " 1     2030-01-31 17:00  Write report\n"
        " 2     -                 Buy milk\n"
    )


def test_23_table_in_fixed_zone(db, capsys, fixed_zone):
    assert main(["--db", db, "add", "t", "--due", "2030-01-31T17:00:00Z"]) == 0
    assert "2030-01-31 19:00" in listed(db, capsys)


def test_24_overdue_and_status(db, capsys, fixed_zone):
    past = "2000-01-01T00:00:00Z"
    future = "2999-01-01T00:00:00Z"
    for title, due in (("past", past), ("future", future), ("donepast", past)):
        assert main(["--db", db, "add", title, "--due", due]) == 0
    assert main(["--db", db, "add", "undated"]) == 0
    assert main(["--db", db, "done", "3"]) == 0
    overdue = listed(db, capsys, "--overdue")
    assert "past" in overdue and "future" not in overdue
    assert "donepast" not in overdue and "undated" not in overdue
    lines = listed(db, capsys).splitlines()
    # The ID column is 2 wide (header "ID"), so the S cell is the character at index 4.
    rows = {line.split()[-1]: line[4] for line in lines[1:]}
    assert rows == {"past": "!", "future": " ", "donepast": "x", "undated": " "}


def test_25_column_widths():
    now = datetime.now(timezone.utc)
    tasks = [
        Task(id=7, title="a", created_at=now),
        Task(id=100, title="b", created_at=now),
    ]
    assert format_tasks(tasks) == " ID  S  DUE  TITLE\n  7     -    a\n100     -    b"
    assert format_tasks([]) == "No tasks."


def test_26_valid_due_formats(db, fixed_zone):
    for value in (
        "2030-01-01T10:00:00+02:00",
        "2030-01-01T10:00:00Z",
        "2030-01-01",
        "9999-12-30T23:59:59Z",
        "9999-12-30T23:59:59.999999Z",
        "1000-01-02T00:00:00Z",
    ):
        assert main(["--db", db, "add", "x", "--due", value]) == 0, value
        assert main(["--db", db, "list"]) == 0, value
    assert iso_datetime("2030-01-01T12:00:00+02:00").utcoffset() == timedelta(hours=2)
    assert iso_datetime("2030-01-01T12:00").tzinfo is None


def test_27_command_required(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    with pytest.raises(SystemExit) as info:
        main([])
    assert info.value.code == 2
    assert "the following arguments are required: COMMAND" in capsys.readouterr().err


def test_28_default_database(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    assert main(["add", "here"]) == 0
    assert (tmp_path / "todo.db").exists()
    assert cli.DEFAULT_DB == "todo.db"


def test_29_python_dash_m(tmp_path):
    result = subprocess.run(
        [sys.executable, "-m", "todo", "--db", str(tmp_path / "s.db"), "add", "hi"],
        cwd=tmp_path, capture_output=True, text=True, timeout=10,
    )
    assert result.returncode == 0
    assert result.stdout == "Added task 1: hi\n"


@pytest.mark.parametrize(
    "exc",
    [KeyError("k"), PermissionError(errno.EACCES, "denied"), BrokenPipeError(errno.EPIPE, "pipe")],
)
def test_30_exceptions_propagate(db, monkeypatch, exc):
    async def boom(self, *args, **kwargs):
        raise exc

    monkeypatch.setattr(TaskStore, "list", boom)
    with pytest.raises(type(exc)) as info:
        main(["--db", db, "list"])
    assert info.value is exc


def test_30_print_oserror_propagates(db, tmp_path, monkeypatch):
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


def test_31_help_output(monkeypatch, capsys):
    monkeypatch.setenv("COLUMNS", "200")
    with pytest.raises(SystemExit) as info:
        parse_arguments(["--help"])
    assert info.value.code == 0
    out = capsys.readouterr().out
    for text in (
        "usage: todo ", "--db PATH", "A small to-do list.",
        "SQLite database file (default: todo.db in the current directory)",
        "add a task", "list tasks", "mark a task as done", "remove a task",
    ):
        assert text in out
    with pytest.raises(SystemExit):
        parse_arguments(["add", "--help"])
    out = capsys.readouterr().out
    for text in (
        "--due DATETIME", "task title",
        "due time, ISO-8601 (times without a UTC offset are local time)",
    ):
        assert text in out
    with pytest.raises(SystemExit):
        parse_arguments(["list", "--help"])
    assert "only tasks that are not done and past due" in capsys.readouterr().out


@pytest.mark.parametrize(
    "args",
    [["done", "99999999999999999999"], ["rm", "9223372036854775808"],
     ["rm", "-9223372036854775809"], ["done", "9223372036854775807"]],
)
def test_32_large_ids(db, capsys, args):
    assert main(["--db", db, *args]) == 1
    err = capsys.readouterr().err
    assert err == f"todo: error: no task with id {args[1]}\n"
    assert "Traceback" not in err


@pytest.mark.parametrize(
    "value",
    ["0001-01-01T00:30", "9999-12-31T23:30:00-01:00", "9999-12-31T00:00:00Z",
     "1000-01-01T23:59:59Z", "1000-01-01T23:59:59.999999Z", "1000-01-02T01:00"],
)
def test_33_due_out_of_range(db, capsys, fixed_zone, value):
    with pytest.raises(SystemExit) as info:
        main(["--db", db, "add", "x", "--due", value])
    assert info.value.code == 2
    err = capsys.readouterr().err
    assert f"due time out of range: {value!r}" in err
    assert "title must not be empty" not in err
    assert listed(db, capsys) == "No tasks.\n"


def test_34_broken_pipe(tmp_path):
    read_fd, write_fd = os.pipe()
    os.close(read_fd)
    try:
        result = subprocess.run(
            [sys.executable, "-m", "todo", "--db", str(tmp_path / "p.db"), "list"],
            cwd=tmp_path, stdout=write_fd, stderr=subprocess.PIPE, timeout=10,
        )
    finally:
        os.close(write_fd)
    assert result.returncode == 1
    assert result.stderr == b""
