import time
from datetime import datetime, timedelta, timezone

import pytest
from pydantic import ValidationError

import todo
from todo.models import Task, ensure_utc

UTC = timezone.utc
PLUS2 = timezone(timedelta(hours=2))


@pytest.fixture
def fixed_zone(monkeypatch):
    monkeypatch.setenv("TZ", "Etc/GMT-2")
    time.tzset()
    yield
    monkeypatch.undo()
    time.tzset()


def test_version_exposed():
    assert isinstance(todo.__version__, str)


def test_init_is_five_lines():
    text = open(todo.__file__).read()
    assert text == (
        '"""A small command-line to-do list backed by SQLite."""\n\n'
        "from importlib.metadata import version\n\n"
        '__version__ = version("todo")\n'
    )


def test_ensure_utc_aware_and_naive(fixed_zone):
    aware = datetime(2030, 1, 1, 12, tzinfo=PLUS2)
    out = ensure_utc(aware)
    assert out == aware and out.utcoffset() == timedelta(0)
    naive = ensure_utc(datetime(2030, 1, 1, 12, 0))
    assert naive == datetime(2030, 1, 1, 10, tzinfo=UTC)
    assert naive.utcoffset() == timedelta(0)


def test_task_normalises_datetimes(fixed_zone):
    c = datetime(2030, 1, 1, 12, tzinfo=PLUS2)
    d = datetime(2030, 1, 2, 12, tzinfo=PLUS2)
    t = Task(id=1, title="t", created_at=c, due_at=d)
    for got, want in ((t.created_at, c), (t.due_at, d)):
        assert got == want and got.utcoffset() == timedelta(0)
    assert Task(id=1, title="t", created_at=c).due_at is None


def test_is_overdue_without_now(fixed_zone):
    now = datetime.now(UTC)
    created = now - timedelta(days=1)
    past = Task(id=1, title="t", created_at=created, due_at=now - timedelta(hours=1))
    assert past.is_overdue() is True
    assert past.model_copy(update={"done": True}).is_overdue() is False
    assert Task(id=1, title="t", created_at=created).is_overdue() is False
    future = Task(id=1, title="t", created_at=created, due_at=now + timedelta(hours=1))
    assert future.is_overdue() is False


def test_is_overdue_with_now():
    d = datetime(2030, 1, 1, 12, tzinfo=UTC)
    t = Task(id=1, title="t", created_at=d, due_at=d)
    assert t.is_overdue(now=d) is False
    after = (d + timedelta(microseconds=1)).astimezone(PLUS2)
    assert t.is_overdue(now=after) is True


@pytest.mark.parametrize("title", ["", "   ", "\t\n"])
def test_blank_title_rejected(title):
    with pytest.raises(ValidationError):
        Task(id=1, title=title, created_at=datetime.now(UTC))


def test_title_kept_unstripped():
    assert Task(id=1, title=" a ", created_at=datetime.now(UTC)).title == " a "


def test_created_at_required():
    with pytest.raises(ValidationError):
        Task(id=1, title="t")
