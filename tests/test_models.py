import time
from datetime import datetime, timedelta, timezone

import pytest
from pydantic import ValidationError

from todo.models import Task, ensure_utc

PLUS2 = timezone(timedelta(hours=2))


@pytest.fixture
def fixed_zone(monkeypatch):
    monkeypatch.setenv("TZ", "Etc/GMT-2")
    time.tzset()
    yield
    monkeypatch.undo()
    time.tzset()


def test_ensure_utc_and_task_normalisation(fixed_zone):
    aware = datetime(2030, 1, 1, 12, 0, tzinfo=PLUS2)
    out = ensure_utc(aware)
    assert out == aware
    assert out.utcoffset() == timedelta(0)
    naive = ensure_utc(datetime(2030, 1, 1, 12, 0))
    assert naive == datetime(2030, 1, 1, 10, 0, tzinfo=timezone.utc)
    assert naive.utcoffset() == timedelta(0)
    task = Task(id=1, title="t", created_at=aware, due_at=aware)
    for value in (task.created_at, task.due_at):
        assert value == aware
        assert value.utcoffset() == timedelta(0)


def test_is_overdue(fixed_zone):
    now = datetime.now(timezone.utc)
    kw = dict(id=1, title="t", created_at=now)
    assert Task(due_at=now - timedelta(hours=1), **kw).is_overdue() is True
    assert Task(due_at=now - timedelta(hours=1), done=True, **kw).is_overdue() is False
    assert Task(**kw).is_overdue() is False
    assert Task(due_at=now + timedelta(hours=1), **kw).is_overdue() is False
    d = datetime(2030, 1, 1, tzinfo=timezone.utc)
    task = Task(due_at=d, **kw)
    assert task.is_overdue(now=d) is False
    after = (d + timedelta(microseconds=1)).astimezone(PLUS2)
    assert task.is_overdue(now=after) is True


@pytest.mark.parametrize("title", ["", "   ", "\t\n"])
def test_blank_title_rejected(title):
    with pytest.raises(ValidationError):
        Task(id=1, title=title, created_at=datetime.now(timezone.utc))


def test_title_kept_unstripped():
    assert Task(id=1, title=" a ", created_at=datetime.now(timezone.utc)).title == " a "


def test_created_at_required():
    with pytest.raises(ValidationError):
        Task(id=1, title="t")
