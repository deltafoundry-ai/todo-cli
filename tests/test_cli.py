import errno
import os
import subprocess
import sys
import time
from datetime import datetime, timedelta, timezone

import pytest

from todo.cli import format_tasks, iso_datetime, main, parse_arguments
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
    return str(tmp_path / "todo.db")


def run_main(db, *argv):
    return main(["--db", db, *argv])


def test_invalid_iso_datetime(db, capsys):
    with pytest.raises(SystemExit) as info:
        run_main(db, "add", "x", "--due", "next tuesday")
    assert info.value.code == 2
    assert capsys.readouterr().err.endswith(
        "invalid ISO-8601 datetime: 'next tuesday' "
        "(example: 2030-01-31T17:00 or 2030-01-31T17:00:00+02:00)\n"
    )


@pytest.mark.parametrize("command", ["done", "rm"])
def test_unknown_id(db, capsys, command):
    assert run_main(db, command, "7") == 1
    captured = capsys.readouterr()
    assert captured.err == "todo: error: no task with id 7\n"
    assert captured.out == ""


@pytest.mark.parametrize("title", ["", "   "])
def test_blank_title(db, capsys, title):
    assert run_main(db, "add", title) == 1
    assert capsys.readouterr().err == "todo: error: title must not be empty\n"
    assert run_main(db, "list") == 0
    assert capsys.readouterr().out == "No tasks.\n"


def test_unusable_database(tmp_path, capsys):
    path = str(tmp_path / "nope" / "x.db")
    assert main(["--db", path, "list"]) == 1
    err = capsys.readouterr().err
    assert err.endswith("\n") and err.count("\n") == 1
    assert err.startswith(f"todo: error: cannot use database {path!r}: ")
    assert "Traceback" not in err


def test_lifecycle(db, capsys):
    assert run_main(db, "add", "write tests") == 0
    assert capsys.readouterr().out == "Added task 1: write tests\n"
    assert run_main(db, "done", "1") == 0
    assert capsys.readouterr().out == "Completed task 1: write tests\n"
    assert run_main(db, "list") == 0
    row = capsys.readouterr().out.splitlines()[1]
    assert row.split("  ")[1] == "x"
    assert run_main(db, "rm", "1") == 0
    assert capsys.readouterr().out == "Removed task 1\n"
    assert run_main(db, "list") == 0
    assert capsys.readouterr().out == "No tasks.\n"


def test_list_table_in_utc(db, capsys, utc_zone):
    assert run_main(db, "add", "Write report", "--due", "2030-01-31T17:00") == 0
    assert run_main(db, "add", "Buy milk") == 0
    capsys.readouterr()
    assert run_main(db, "list") == 0
    assert capsys.readouterr().out == (
        "ID  S  DUE               TITLE\n"
        " 1     2030-01-31 17:00  Write report\n"
        " 2     -                 Buy milk\n"
    )


def test_due_shown_in_local_zone(db, capsys, fixed_zone):
    assert run_main(db, "add", "t", "--due", "2030-01-31T17:00:00Z") == 0
    capsys.readouterr()
    assert run_main(db, "list") == 0
    assert "2030-01-31 19:00" in capsys.readouterr().out


def test_status_column_and_overdue_filter(db, capsys, fixed_zone):
    assert run_main(db, "add", "past", "--due", "2000-01-01T00:00") == 0
    assert run_main(db, "add", "future", "--due", "2999-01-01T00:00") == 0
    assert run_main(db, "add", "finished", "--due", "2000-01-01T00:00") == 0
    assert run_main(db, "add", "undated") == 0
    assert run_main(db, "done", "3") == 0
    capsys.readouterr()

    assert run_main(db, "list", "--overdue") == 0
    out = capsys.readouterr().out
    assert "past" in out
    for other in ("future", "finished", "undated"):
        assert other not in out

    assert run_main(db, "list") == 0
    rows = {
        line.split("  ", 3)[-1].strip(): line
        for line in capsys.readouterr().out.splitlines()[1:]
    }
    status = {title: row[4] for title, row in rows.items()}
    assert status == {"past": "!", "future": " ", "finished": "x", "undated": " "}


def test_format_tasks_widths():
    now = datetime.now(timezone.utc)
    tasks = [
        Task(id=7, title="a", created_at=now),
        Task(id=100, title="b", created_at=now),
    ]
    assert format_tasks(tasks) == " ID  S  DUE  TITLE\n  7     -    a\n100     -    b"
    assert format_tasks([]) == "No tasks."


@pytest.mark.parametrize(
    "value",
    [
        "2030-01-01T10:00:00+02:00",
        "2030-01-01T10:00:00Z",
        "2030-01-01",
        "9999-12-30T23:59:59Z",
        "9999-12-30T23:59:59.999999Z",
        "1000-01-02T00:00:00Z",
    ],
)
def test_due_accepted(db, capsys, fixed_zone, value):
    assert run_main(db, "add", "x", "--due", value) == 0
    assert run_main(db, "list") == 0
    capsys.readouterr()


def test_iso_datetime_unconverted():
    aware = iso_datetime("2030-01-01T12:00:00+02:00")
    assert aware.utcoffset() == timedelta(hours=2)
    assert iso_datetime("2030-01-01T12:00").tzinfo is None


def test_no_command(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    with pytest.raises(SystemExit) as info:
        main([])
    assert info.value.code == 2
    assert "the following arguments are required: COMMAND" in capsys.readouterr().err


def test_default_database_in_cwd(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    assert main(["add", "here"]) == 0
    assert (tmp_path / "todo.db").exists()
    capsys.readouterr()


def test_python_dash_m(tmp_path):
    proc = subprocess.run(
        [sys.executable, "-m", "todo", "--db", str(tmp_path / "t.db"), "add", "hi"],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        timeout=10,
    )
    assert proc.returncode == 0
    assert proc.stdout == "Added task 1: hi\n"


@pytest.mark.parametrize(
    "exc",
    [
        KeyError("k"),
        PermissionError(errno.EACCES, "denied"),
        BrokenPipeError(errno.EPIPE, "pipe"),
    ],
)
def test_other_exceptions_propagate(db, monkeypatch, exc):
    async def boom(self, *args, **kwargs):
        raise exc

    monkeypatch.setattr(TaskStore, "list", boom)
    with pytest.raises(type(exc)) as info:
        run_main(db, "list")
    assert info.value is exc


def test_print_oserror_propagates(db, tmp_path, monkeypatch):
    sink = open(tmp_path / "sink", "w")

    class FullStdout:
        def write(self, text):
            raise OSError(errno.ENOSPC, "No space left on device")

        def flush(self):
            pass

        def fileno(self):
            return sink.fileno()

    monkeypatch.setattr(sys, "stdout", FullStdout())
    try:
        with pytest.raises(OSError) as info:
            run_main(db, "list")
    finally:
        sink.close()
    assert info.value.errno == errno.ENOSPC


def test_help_output(monkeypatch, capsys):
    monkeypatch.setenv("COLUMNS", "200")

    def help_of(*argv):
        with pytest.raises(SystemExit) as info:
            parse_arguments([*argv, "--help"])
        assert info.value.code == 0
        return capsys.readouterr().out

    top = help_of()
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
        assert text in top
    add = help_of("add")
    for text in (
        "--due DATETIME",
        "task title",
        "due time, ISO-8601 (times without a UTC offset are local time)",
    ):
        assert text in add
    assert "only tasks that are not done and past due" in help_of("list")


@pytest.mark.parametrize(
    "command,task_id",
    [
        ("done", "99999999999999999999"),
        ("rm", "9223372036854775808"),
        ("rm", "-9223372036854775809"),
        ("done", "9223372036854775807"),
    ],
)
def test_ids_out_of_range(db, capsys, command, task_id):
    assert run_main(db, command, task_id) == 1
    err = capsys.readouterr().err
    assert err == f"todo: error: no task with id {task_id}\n"
    assert "Traceback" not in err


@pytest.mark.parametrize(
    "value",
    [
        "0001-01-01T00:30",
        "9999-12-31T23:30:00-01:00",
        "9999-12-31T00:00:00Z",
        "1000-01-01T23:59:59Z",
        "1000-01-01T23:59:59.999999Z",
        "1000-01-02T01:00",
    ],
)
def test_due_out_of_range(db, capsys, fixed_zone, value):
    with pytest.raises(SystemExit) as info:
        run_main(db, "add", "x", "--due", value)
    assert info.value.code == 2
    err = capsys.readouterr().err
    assert f"due time out of range: {value!r}" in err
    assert "title must not be empty" not in err
    assert run_main(db, "list") == 0
    assert capsys.readouterr().out == "No tasks.\n"


def test_broken_pipe_on_stdout(tmp_path):
    read_fd, write_fd = os.pipe()
    os.close(read_fd)
    try:
        proc = subprocess.run(
            [sys.executable, "-m", "todo", "--db", str(tmp_path / "t.db"), "list"],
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

