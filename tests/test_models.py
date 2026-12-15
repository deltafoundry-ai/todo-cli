import time
from datetime import datetime, timedelta, timezone

import pytest
from pydantic import ValidationError

from todo.models import Task, ensure_utc


@pytest.fixture
def gmt_plus_2(monkeypatch):
    monkeypatch.setenv("TZ", "Etc/GMT-2")
    time.tzset()
    yield
    monkeypatch.undo()
    time.tzset()


def test_ensure_utc_aware_and_naive(gmt_plus_2):
    aware = datetime(2030, 1, 1, 12, 0, tzinfo=timezone(timedelta(hours=2)))
    out = ensure_utc(aware)
    assert out.utcoffset() == timedelta(0)
    assert out == aware
    assert out == datetime(2030, 1, 1, 10, 0, tzinfo=timezone.utc)

    naive = ensure_utc(datetime(2030, 1, 1, 12, 0))
    assert naive.utcoffset() == timedelta(0)
    assert naive == datetime(2030, 1, 1, 10, 0, tzinfo=timezone.utc)


def test_is_overdue():
    now = datetime.now(timezone.utc)
    past = Task(id=1, title="t", created_at=now, due_at=now - timedelta(hours=1))
    assert past.is_overdue() is True
    assert past.model_copy(update={"done": True}).is_overdue() is False
    assert Task(id=1, title="t", created_at=now).is_overdue() is False
    future = Task(id=1, title="t", created_at=now, due_at=now + timedelta(hours=1))
    assert future.is_overdue() is False
    assert future.is_overdue(now=now + timedelta(hours=2)) is True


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


def test_fields_normalised_to_utc():
    tz2 = timezone(timedelta(hours=2))
    t = Task(
        id=1,
        title="t",
        created_at=datetime(2030, 1, 1, 12, tzinfo=tz2),
        due_at=datetime(2030, 1, 2, 12, tzinfo=tz2),
    )
    assert t.created_at.utcoffset() == timedelta(0)
    assert t.due_at.utcoffset() == timedelta(0)
    assert t.due_at == datetime(2030, 1, 2, 10, tzinfo=timezone.utc)
