import os
import subprocess
import sys
from datetime import datetime, timedelta

import pytest

from todo.cli import main


@pytest.fixture
def db(tmp_path):
    return str(tmp_path / "cli.db")


def todo(db, *args):
    return main(["--db", db, *args])


def test_add_list_done_rm(db, capsys):
    assert todo(db, "add", "write tests") == 0
    assert "Added task 1: write tests" in capsys.readouterr().out

    assert todo(db, "list") == 0
    out = capsys.readouterr().out
    assert "write tests" in out and "ID" in out

    assert todo(db, "done", "1") == 0
    assert "Completed task 1" in capsys.readouterr().out
    todo(db, "list")
    assert " x " in capsys.readouterr().out

    assert todo(db, "rm", "1") == 0
    assert "Removed task 1" in capsys.readouterr().out
    todo(db, "list")
    assert capsys.readouterr().out.strip() == "No tasks."


def test_list_overdue(db, capsys):
    past = (datetime.now() - timedelta(days=2)).isoformat(timespec="minutes")
    future = (datetime.now() + timedelta(days=2)).isoformat(timespec="minutes")
    todo(db, "add", "late", "--due", past)
    todo(db, "add", "early", "--due", future)
    todo(db, "add", "late but done", "--due", past)
    todo(db, "add", "undated")
    todo(db, "done", "3")
    capsys.readouterr()

    assert todo(db, "list", "--overdue") == 0
    out = capsys.readouterr().out
    assert "late" in out
    assert "early" not in out and "done" not in out and "undated" not in out


def test_due_accepts_offset_and_z(db, capsys):
    assert todo(db, "add", "a", "--due", "2030-01-01T10:00:00+02:00") == 0
    assert todo(db, "add", "b", "--due", "2030-01-01T10:00:00Z") == 0
    assert todo(db, "add", "c", "--due", "2030-01-01") == 0


def test_invalid_due_exits_2(db, capsys):
    with pytest.raises(SystemExit) as e:
        todo(db, "add", "x", "--due", "next tuesday")
    assert e.value.code == 2
    assert "invalid ISO-8601" in capsys.readouterr().err


@pytest.mark.parametrize("cmd", ["done", "rm"])
def test_missing_id_is_an_error(db, cmd, capsys):
    assert todo(db, cmd, "7") == 1
    assert "no task with id 7" in capsys.readouterr().err


def test_empty_title_is_an_error(db, capsys):
    assert todo(db, "add", "") == 1
    assert "title must not be empty" in capsys.readouterr().err


def test_unusable_db_path(tmp_path, capsys):
    assert main(["--db", str(tmp_path / "nope" / "x.db"), "list"]) == 1
    assert "cannot use database" in capsys.readouterr().err


def test_default_db_is_todo_db_in_cwd(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    assert main(["add", "here"]) == 0
    assert (tmp_path / "todo.db").exists()


def test_command_required(capsys):
    with pytest.raises(SystemExit) as e:
        main([])
    assert e.value.code == 2


def test_module_entry_point(tmp_path):
    env = {**os.environ, "PYTHONPATH": os.pathsep.join(sys.path)}
    r = subprocess.run(
        [sys.executable, "-m", "todo", "--db", str(tmp_path / "m.db"), "add", "hi"],
        capture_output=True, text=True, env=env,
    )
    assert r.returncode == 0, r.stderr
    assert "Added task 1: hi" in r.stdout
