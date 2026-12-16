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
    result = ensure_utc(aware)
    assert result.utcoffset() == timedelta(0)
    assert result == aware
    assert result == datetime(2030, 1, 1, 10, 0, tzinfo=timezone.utc)

    naive = ensure_utc(datetime.fromisoformat("2030-01-01T12:00"))
    assert naive.utcoffset() == timedelta(0)
    assert naive == datetime(2030, 1, 1, 10, 0, tzinfo=timezone.utc)


def test_is_overdue_without_now(fixed_zone):
    now = datetime.now(timezone.utc)
    hour = timedelta(hours=1)
    past = Task(id=1, title="t", created_at=now, due_at=now - hour)
    assert past.is_overdue() is True
    assert past.model_copy(update={"done": True}).is_overdue() is False
    assert Task(id=2, title="t", created_at=now).is_overdue() is False
    future = Task(id=3, title="t", created_at=now, due_at=now + hour)
    assert future.is_overdue() is False


def test_is_overdue_explicit_now_is_strict():
    base = datetime(2030, 1, 1, tzinfo=timezone.utc)
    task = Task(id=1, title="t", created_at=base, due_at=base)
    assert task.is_overdue(base) is False
    assert task.is_overdue(base + timedelta(seconds=1)) is True
    assert task.is_overdue(base.astimezone(PLUS2) + timedelta(seconds=1)) is True


@pytest.mark.parametrize("title", ["", "   ", "\t\n"])
def test_blank_title_rejected(title):
    with pytest.raises(ValidationError):
        Task(id=1, title=title, created_at=datetime.now(timezone.utc))


def test_title_kept_unstripped():
    task = Task(id=1, title=" a ", created_at=datetime.now(timezone.utc))
    assert task.title == " a "


def test_created_at_required():
    with pytest.raises(ValidationError):
        Task(id=1, title="t")


def test_datetimes_normalized_to_utc():
    task = Task(
        id=1,
        title="t",
        created_at=datetime(2030, 1, 1, 12, tzinfo=PLUS2),
        due_at=datetime(2030, 1, 1, 12, tzinfo=PLUS2),
    )
    assert task.created_at.utcoffset() == timedelta(0)
    assert task.due_at.utcoffset() == timedelta(0)
    assert task.due_at.hour == 10
