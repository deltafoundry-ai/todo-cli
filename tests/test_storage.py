import asyncio
import re
import time
from datetime import datetime, timedelta, timezone

import pytest
from pydantic import ValidationError

from todo.storage import TaskStore

UTC = timezone.utc


@pytest.fixture
def gmt_plus_2(monkeypatch):
    monkeypatch.setenv("TZ", "Etc/GMT-2")
    time.tzset()
    yield
    monkeypatch.undo()
    time.tzset()


def run(coro):
    return asyncio.run(coro)


def test_blank_titles_write_nothing():
    async def go():
        async with TaskStore(":memory:") as s:
            for bad in ("", "   "):
                with pytest.raises(ValidationError):
                    await s.add(bad)
            assert await s.list() == []

    run(go())


def test_ids_never_reused():
    async def go():
        async with TaskStore(":memory:") as s:
            await s.add("a")
            await s.add("b")
            assert await s.remove(2) is True
            assert (await s.add("c")).id == 3

    run(go())


def test_add_and_get():
    async def go():
        async with TaskStore(":memory:") as s:
            t = await s.add("buy milk")
            assert t.id == 1
            assert t.title == "buy milk"
            assert t.done is False
            assert t.due_at is None
            assert abs(datetime.now(UTC) - t.created_at) < timedelta(seconds=5)
            assert await s.get(1) == t
            assert await s.get(99) is None

    run(go())


def test_persists_across_stores(tmp_path):
    path = tmp_path / "t.db"
    due = datetime(2030, 1, 1, tzinfo=UTC)

    async def go():
        async with TaskStore(path) as s:
            await s.add("x", due_at=due)
        async with TaskStore(path) as s2:
            tasks = await s2.list()
            assert [(t.title, t.due_at) for t in tasks] == [("x", due)]

    run(go())


def test_due_times_in_fixed_zone(gmt_plus_2):
    aware = datetime(2030, 1, 1, 12, tzinfo=timezone(timedelta(hours=2)))

    async def go():
        async with TaskStore(":memory:") as s:
            a = await s.add("a", due_at=aware)
            assert a.due_at == aware
            assert a.due_at.utcoffset() == timedelta(0)
            b = await s.add("b", due_at=datetime(2030, 1, 1, 12, 0))
            assert b.due_at == datetime(2030, 1, 1, 10, 0, tzinfo=UTC)
            assert b.due_at.utcoffset() == timedelta(0)

    run(go())


def test_overdue_millisecond_precision():
    base = datetime(2030, 1, 1, 12, 0, 0, tzinfo=UTC)

    async def go():
        async with TaskStore(":memory:") as s:
            first = await s.add("first", due_at=base)
            await s.add("second", due_at=base + timedelta(milliseconds=500))
            got = await s.list(overdue=True, now=base + timedelta(milliseconds=100))
            assert [t.id for t in got] == [first.id]

    run(go())


def test_stored_text_format():
    async def go():
        async with TaskStore(":memory:") as s:
            await s.add("x", due_at=datetime(2030, 1, 1, tzinfo=UTC))
            async with s.db.execute("SELECT due_at, created_at FROM tasks") as cur:
                row = await cur.fetchone()
            assert row["due_at"] == "2030-01-01T00:00:00.000000+00:00"
            assert re.match(r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{6}\+00:00$", row["created_at"])

    run(go())


def test_list_and_overdue_ordering():
    now = datetime.now(UTC)

    async def go():
        async with TaskStore(":memory:") as s:
            await s.add("none")
            await s.add("yesterday", due_at=now - timedelta(days=1))
            await s.add("tomorrow", due_at=now + timedelta(days=1))
            await s.add("done", due_at=now - timedelta(days=1))
            await s.mark_done(4)
            await s.add("old", due_at=now - timedelta(days=31))
            assert [t.id for t in await s.list()] == [1, 2, 3, 4, 5]
            assert [t.id for t in await s.list(overdue=True)] == [5, 2]

    run(go())


def test_overdue_default_now():
    now = datetime.now(UTC)

    async def go():
        async with TaskStore(":memory:") as s:
            await s.add("late", due_at=now - timedelta(minutes=1))
            await s.add("later", due_at=now + timedelta(hours=1))
            assert [t.title for t in await s.list(overdue=True)] == ["late"]

    run(go())


def test_mark_done():
    async def go():
        async with TaskStore(":memory:") as s:
            await s.add("a")
            t = await s.mark_done(1)
            assert t is not None and t.done is True
            assert (await s.get(1)).done is True
            again = await s.mark_done(1)
            assert again is not None and again.done is True
            assert await s.mark_done(42) is None

    run(go())


def test_remove():
    async def go():
        async with TaskStore(":memory:") as s:
            await s.add("a")
            assert await s.remove(1) is True
            assert await s.remove(1) is False
            assert await s.list() == []

    run(go())


def _assert_closed(store):
    with pytest.raises(RuntimeError) as ei:
        store.db
    assert str(ei.value) == "TaskStore is not open; use 'async with'"


def test_db_closed_states(tmp_path):
    path = tmp_path / "t.db"

    async def go():
        never = TaskStore(path)
        _assert_closed(never)

        normal = TaskStore(path)
        async with normal:
            assert normal.db is not None
        _assert_closed(normal)

        failing = TaskStore(path)
        with pytest.raises(ValueError):
            async with failing:
                raise ValueError("boom")
        _assert_closed(failing)

    run(go())
