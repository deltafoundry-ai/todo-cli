import asyncio
import re
import time
from datetime import datetime, timedelta, timezone

import pytest
from pydantic import ValidationError

from todo.storage import TaskStore

PLUS2 = timezone(timedelta(hours=2))
NOT_OPEN = "TaskStore is not open; use 'async with'"


@pytest.fixture
def fixed_zone(monkeypatch):
    monkeypatch.setenv("TZ", "Etc/GMT-2")
    time.tzset()
    yield
    monkeypatch.undo()
    time.tzset()


def run(coro):
    return asyncio.run(coro)


def test_invalid_title_writes_nothing():
    async def go():
        async with TaskStore(":memory:") as s:
            for title in ("", "   "):
                with pytest.raises(ValidationError):
                    await s.add(title)
            assert await s.list() == []

    run(go())


def test_ids_not_reused():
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
            assert t.id == 1 and t.title == "buy milk"
            assert t.done is False and t.due_at is None
            assert abs(datetime.now(timezone.utc) - t.created_at) < timedelta(seconds=5)
            assert await s.get(1) == t
            assert await s.get(99) is None

    run(go())


def test_persists_across_stores(tmp_path):
    path = tmp_path / "t.db"
    due = datetime(2030, 1, 1, tzinfo=timezone.utc)

    async def go():
        async with TaskStore(path) as s:
            await s.add("x", due)
        async with TaskStore(path) as s:
            tasks = await s.list()
            assert [(t.title, t.due_at) for t in tasks] == [("x", due)]

    run(go())


def test_due_time_round_trip_in_zone(fixed_zone):
    aware = datetime(2030, 1, 1, 12, 0, tzinfo=PLUS2)

    async def go():
        async with TaskStore(":memory:") as s:
            a = await s.add("a", aware)
            b = await s.add("b", datetime(2030, 1, 1, 12, 0))
            ra, rb = await s.get(a.id), await s.get(b.id)
            assert ra.due_at == aware and ra.due_at.utcoffset() == timedelta(0)
            assert rb.due_at == datetime(2030, 1, 1, 10, 0, tzinfo=timezone.utc)
            assert rb.due_at.utcoffset() == timedelta(0)

    run(go())


def test_overdue_boundaries():
    base = datetime(2030, 1, 1, tzinfo=timezone.utc)

    async def go():
        async with TaskStore(":memory:") as s:
            await s.add("a", base)
            await s.add("b", base + timedelta(milliseconds=500))
            now = base + timedelta(milliseconds=100)
            assert [t.id for t in await s.list(overdue=True, now=now)] == [1]
            assert await s.list(overdue=True, now=base) == []
            assert [t.id for t in await s.list(overdue=True, now=now.astimezone(PLUS2))] == [1]

    run(go())


def test_stored_text_format():
    due = datetime(2030, 1, 1, tzinfo=timezone.utc)

    async def go():
        async with TaskStore(":memory:") as s:
            await s.add("a", due)
            async with s.db.execute("SELECT due_at, created_at FROM tasks") as cur:
                row = await cur.fetchone()
            assert row[0] == "2030-01-01T00:00:00.000000+00:00"
            assert re.match(r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{6}\+00:00$", row[1])

    run(go())


def test_list_ordering():
    now = datetime.now(timezone.utc)
    day = timedelta(days=1)

    async def go():
        async with TaskStore(":memory:") as s:
            await s.add("1")
            await s.add("2", now - day)
            await s.add("3", now + day)
            await s.add("4", now - day)
            await s.mark_done(4)
            await s.add("5", now - 31 * day)
            same = now - 3 * day
            await s.add("6", same)
            await s.add("7", same)
            assert [t.id for t in await s.list()] == [1, 2, 3, 4, 5, 6, 7]
            assert [t.id for t in await s.list(overdue=True)] == [5, 6, 7, 2]

    run(go())


def test_overdue_default_now(fixed_zone):
    now = datetime.now(timezone.utc)

    async def go():
        async with TaskStore(":memory:") as s:
            await s.add("past", now - timedelta(minutes=1))
            await s.add("future", now + timedelta(hours=1))
            assert [t.title for t in await s.list(overdue=True)] == ["past"]

    run(go())


def test_mark_done():
    async def go():
        async with TaskStore(":memory:") as s:
            await s.add("a")
            assert (await s.mark_done(1)).done is True
            assert (await s.get(1)).done is True
            assert (await s.mark_done(1)).done is True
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


def test_db_not_open(tmp_path):
    def check(store):
        with pytest.raises(RuntimeError) as info:
            store.db
        assert type(info.value) is RuntimeError
        assert str(info.value) == NOT_OPEN

    async def go():
        store = TaskStore(tmp_path / "a.db")
        check(store)
        async with store:
            assert store.db is not None
        check(store)
        store2 = TaskStore(tmp_path / "b.db")
        with pytest.raises(KeyError):
            async with store2:
                raise KeyError("boom")
        check(store2)

    run(go())
