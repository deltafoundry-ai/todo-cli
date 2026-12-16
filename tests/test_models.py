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


def test_ensure_utc_aware_and_naive(fixed_zone):
    aware = datetime(2030, 1, 1, 12, 0, tzinfo=PLUS2)
    out = ensure_utc(aware)
    assert out == aware
    assert out.utcoffset() == timedelta(0)
    naive = ensure_utc(datetime(2030, 1, 1, 12, 0))
    assert naive == datetime(2030, 1, 1, 10, 0, tzinfo=timezone.utc)
    assert naive.utcoffset() == timedelta(0)


def test_task_normalizes_datetimes(fixed_zone):
    c = datetime(2030, 1, 1, 12, 0, tzinfo=PLUS2)
    d = datetime(2030, 1, 2, 12, 0, tzinfo=PLUS2)
    t = Task(id=1, title="t", created_at=c, due_at=d)
    assert t.created_at == c and t.due_at == d
    assert t.created_at.utcoffset() == timedelta(0)
    assert t.due_at.utcoffset() == timedelta(0)
    n = Task(id=1, title="t", created_at=datetime(2030, 1, 1, 12, 0))
    assert n.created_at == datetime(2030, 1, 1, 10, 0, tzinfo=timezone.utc)


def test_is_overdue_without_now(fixed_zone):
    now = datetime.now(timezone.utc)
    past = Task(id=1, title="t", created_at=now, due_at=now - timedelta(hours=1))
    assert past.is_overdue() is True
    assert past.model_copy(update={"done": True}).is_overdue() is False
    assert Task(id=1, title="t", created_at=now).is_overdue() is False
    future = Task(id=1, title="t", created_at=now, due_at=now + timedelta(hours=1))
    assert future.is_overdue() is False


def test_is_overdue_with_now(fixed_zone):
    d = datetime(2030, 1, 1, tzinfo=timezone.utc)
    t = Task(id=1, title="t", created_at=d, due_at=d)
    assert t.is_overdue(now=d) is False
    later = (d + timedelta(microseconds=1)).astimezone(PLUS2)
    assert t.is_overdue(now=later) is True
    assert t.is_overdue(now=d.astimezone(PLUS2)) is False


@pytest.mark.parametrize("title", ["", "   ", "\t\n"])
def test_blank_title_rejected(title):
    with pytest.raises(ValidationError):
        Task(id=1, title=title, created_at=datetime.now(timezone.utc))


def test_title_kept_unstripped():
    t = Task(id=1, title=" a ", created_at=datetime.now(timezone.utc))
    assert t.title == " a "


def test_created_at_required():
    with pytest.raises(ValidationError):
        Task(id=1, title="t")
