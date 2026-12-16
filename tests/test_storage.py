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


def test_blank_title_writes_no_row():
    async def go():
        async with TaskStore(":memory:") as store:
            for title in ("", "   "):
                with pytest.raises(ValidationError):
                    await store.add(title)
            assert await store.list() == []

    run(go())


def test_ids_not_reused():
    async def go():
        async with TaskStore(":memory:") as store:
            await store.add("a")
            await store.add("b")
            assert await store.remove(2) is True
            c = await store.add("c")
            assert c.id == 3

    run(go())


def test_add_and_get():
    async def go():
        async with TaskStore(":memory:") as store:
            task = await store.add("buy milk")
            assert task.id == 1
            assert task.title == "buy milk"
            assert task.done is False
            assert task.due_at is None
            assert abs(datetime.now(timezone.utc) - task.created_at) < timedelta(seconds=5)
            assert await store.get(1) == task
            assert await store.get(99) is None

    run(go())


def test_persists_across_stores(tmp_path):
    path = tmp_path / "t.db"
    due = datetime(2030, 1, 1, 12, tzinfo=PLUS2)

    async def go():
        async with TaskStore(path) as store:
            await store.add("keep", due)
        async with TaskStore(path) as store:
            tasks = await store.list()
            assert [t.title for t in tasks] == ["keep"]
            assert tasks[0].due_at == due

    run(go())


def test_due_times_read_back(fixed_zone):
    async def go():
        async with TaskStore(":memory:") as store:
            aware = datetime(2030, 1, 1, 12, tzinfo=PLUS2)
            t1 = await store.add("aware", aware)
            assert t1.due_at == aware
            assert t1.due_at.utcoffset() == timedelta(0)
            t2 = await store.add("naive", datetime.fromisoformat("2030-01-01T12:00"))
            assert t2.due_at == datetime(2030, 1, 1, 10, tzinfo=timezone.utc)
            assert t2.due_at.utcoffset() == timedelta(0)
            assert (await store.get(2)).due_at == t2.due_at

    run(go())


def test_overdue_boundaries():
    base = datetime(2030, 1, 1, tzinfo=timezone.utc)
    ms = timedelta(milliseconds=1)

    async def go():
        async with TaskStore(":memory:") as store:
            await store.add("first", base)
            await store.add("second", base + 500 * ms)
            got = await store.list(overdue=True, now=base + 100 * ms)
            assert [t.title for t in got] == ["first"]
            assert await store.list(overdue=True, now=base) == []
            local = (base + 100 * ms).astimezone(PLUS2)
            got = await store.list(overdue=True, now=local)
            assert [t.title for t in got] == ["first"]

    run(go())


def test_stored_format():
    async def go():
        async with TaskStore(":memory:") as store:
            await store.add("t", datetime(2030, 1, 1, tzinfo=timezone.utc))
            async with store.db.execute("SELECT due_at, created_at FROM tasks") as cur:
                row = await cur.fetchone()
            assert row["due_at"] == "2030-01-01T00:00:00.000000+00:00"
            assert re.match(
                r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{6}\+00:00$", row["created_at"]
            )

    run(go())


def test_overdue_listing_order():
    now = datetime.now(timezone.utc)
    day = timedelta(days=1)

    async def go():
        async with TaskStore(":memory:") as store:
            await store.add("none")
            await store.add("yesterday", now - day)
            await store.add("tomorrow", now + day)
            await store.add("done", now - day)
            await store.mark_done(4)
            await store.add("old", now - 31 * day)
            same = now - 3 * day
            await store.add("same1", same)
            await store.add("same2", same)
            assert [t.id for t in await store.list()] == [1, 2, 3, 4, 5, 6, 7]
            assert [t.id for t in await store.list(overdue=True)] == [5, 6, 7, 2]

    run(go())


def test_overdue_default_now(fixed_zone):
    now = datetime.now(timezone.utc)

    async def go():
        async with TaskStore(":memory:") as store:
            await store.add("recent", now - timedelta(minutes=1))
            await store.add("later", now + timedelta(hours=1))
            got = await store.list(overdue=True)
            assert [t.title for t in got] == ["recent"]

    run(go())


def test_mark_done():
    async def go():
        async with TaskStore(":memory:") as store:
            await store.add("t")
            assert (await store.mark_done(1)).done is True
            assert (await store.get(1)).done is True
            assert (await store.mark_done(1)).done is True
            assert await store.mark_done(42) is None

    run(go())


def test_remove():
    async def go():
        async with TaskStore(":memory:") as store:
            await store.add("t")
            assert await store.remove(1) is True
            assert await store.remove(1) is False
            assert await store.list() == []

    run(go())


def _assert_not_open(store):
    with pytest.raises(RuntimeError) as info:
        store.db
    assert type(info.value) is RuntimeError
    assert str(info.value) == NOT_OPEN


def test_db_closed_states():
    async def go():
        never = TaskStore(":memory:")
        _assert_not_open(never)

        normal = TaskStore(":memory:")
        async with normal:
            assert normal.db is not None
        _assert_not_open(normal)

        failing = TaskStore(":memory:")
        with pytest.raises(KeyError):
            async with failing:
                raise KeyError("boom")
        _assert_not_open(failing)

    run(go())
