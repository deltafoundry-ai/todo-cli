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


def test_add_blank_titles_write_nothing():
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
        async with TaskStore(path) as s2:
            tasks = await s2.list()
            assert [(t.title, t.due_at) for t in tasks] == [("x", due)]

    run(go())


def test_due_time_zone_roundtrip(fixed_zone):
    async def go():
        async with TaskStore(":memory:") as s:
            aware = datetime(2030, 1, 1, 12, 0, tzinfo=PLUS2)
            t = await s.add("a", aware)
            assert t.due_at == aware and t.due_at.utcoffset() == timedelta(0)
            n = await s.add("b", datetime(2030, 1, 1, 12, 0))
            assert n.due_at == datetime(2030, 1, 1, 10, 0, tzinfo=timezone.utc)
            assert n.due_at.utcoffset() == timedelta(0)

    run(go())


def test_overdue_boundaries():
    base = datetime(2030, 1, 1, tzinfo=timezone.utc)
    ms = lambda n: timedelta(milliseconds=n)  # noqa: E731

    async def go():
        async with TaskStore(":memory:") as s:
            await s.add("first", base)
            await s.add("second", base + ms(500))
            assert [t.title for t in await s.list(overdue=True, now=base + ms(100))] == ["first"]
            assert await s.list(overdue=True, now=base) == []
            at2 = (base + ms(100)).astimezone(PLUS2)
            assert [t.title for t in await s.list(overdue=True, now=at2)] == ["first"]

    run(go())


def test_stored_format():
    async def go():
        async with TaskStore(":memory:") as s:
            await s.add("x", datetime(2030, 1, 1, tzinfo=timezone.utc))
            async with s.db.execute("SELECT due_at, created_at FROM tasks") as cur:
                row = await cur.fetchone()
            assert row["due_at"] == "2030-01-01T00:00:00.000000+00:00"
            assert re.match(r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{6}\+00:00$", row["created_at"])

    run(go())


def test_list_and_overdue_ordering():
    now = datetime.now(timezone.utc)
    day = timedelta(days=1)
    same = now - 3 * day

    async def go():
        async with TaskStore(":memory:") as s:
            await s.add("1")
            await s.add("2", now - day)
            await s.add("3", now + day)
            t4 = await s.add("4", now - day)
            await s.mark_done(t4.id)
            await s.add("5", now - 31 * day)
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


def test_db_raises_when_not_open(tmp_path):
    def check(store):
        with pytest.raises(RuntimeError) as info:
            store.db
        assert str(info.value) == NOT_OPEN

    check(TaskStore(tmp_path / "a.db"))

    async def normal():
        store = TaskStore(tmp_path / "b.db")
        async with store:
            assert store.db is not None
        return store

    check(run(normal()))

    async def excepting():
        store = TaskStore(tmp_path / "c.db")
        with pytest.raises(ValueError):
            async with store:
                raise ValueError("boom")
        return store

    check(run(excepting()))
