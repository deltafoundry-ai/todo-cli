import asyncio
from datetime import datetime, timedelta, timezone

import pytest
from pydantic import ValidationError

from todo.models import Task
from todo.storage import TaskStore

NOW = datetime.now(timezone.utc)


def run(coro):
    return asyncio.run(coro)


@pytest.fixture
def db(tmp_path):
    return tmp_path / "t.db"


def test_add_and_get(db):
    async def go():
        async with TaskStore(db) as s:
            t = await s.add("buy milk")
            assert t.id == 1
            assert t.title == "buy milk"
            assert t.done is False
            assert t.due_at is None
            assert abs(t.created_at - datetime.now(timezone.utc)) < timedelta(seconds=5)
            assert await s.get(1) == t
            assert await s.get(99) is None

    run(go())


def test_persists_across_connections(db):
    async def go():
        async with TaskStore(db) as s:
            await s.add("a", due_at=NOW + timedelta(days=1))
        async with TaskStore(db) as s:
            [t] = await s.list()
            assert t.title == "a"
            assert t.due_at is not None

    run(go())


def test_ids_are_not_reused_after_delete(db):
    async def go():
        async with TaskStore(db) as s:
            await s.add("a")
            await s.add("b")
            assert await s.remove(2)
            assert (await s.add("c")).id == 3

    run(go())


def test_empty_title_rejected(db):
    async def go():
        async with TaskStore(db) as s:
            with pytest.raises(ValidationError):
                await s.add("")
            assert await s.list() == []

    run(go())


def test_due_roundtrip_with_offset_and_naive(db):
    async def go():
        aware = datetime(2030, 1, 1, 12, 0, tzinfo=timezone(timedelta(hours=2)))
        naive = datetime(2030, 1, 1, 12, 0)
        async with TaskStore(db) as s:
            a = await s.add("aware", due_at=aware)
            n = await s.add("naive", due_at=naive)
        assert a.due_at == aware
        assert a.due_at.utcoffset() == timedelta(0)  # normalised to UTC
        assert n.due_at == naive.astimezone()  # naive means local time

    run(go())


def test_mark_done_and_missing(db):
    async def go():
        async with TaskStore(db) as s:
            await s.add("a")
            t = await s.mark_done(1)
            assert t is not None and t.done is True
            assert (await s.get(1)).done is True
            assert await s.mark_done(42) is None

    run(go())


def test_remove(db):
    async def go():
        async with TaskStore(db) as s:
            await s.add("a")
            assert await s.remove(1) is True
            assert await s.remove(1) is False
            assert await s.list() == []

    run(go())


def test_list_overdue(db):
    async def go():
        past = NOW - timedelta(days=1)
        future = NOW + timedelta(days=1)
        async with TaskStore(db) as s:
            await s.add("no due")  # 1
            await s.add("past", due_at=past)  # 2
            await s.add("future", due_at=future)  # 3
            await s.add("past but done", due_at=past)  # 4
            await s.add("long ago", due_at=past - timedelta(days=30))  # 5
            await s.mark_done(4)

            assert [t.id for t in await s.list()] == [1, 2, 3, 4, 5]
            # Overdue: not done, due in the past; most overdue first.
            assert [t.id for t in await s.list(overdue=True)] == [5, 2]

    run(go())


def test_overdue_compares_fractional_seconds(db):
    """Due times with and without microseconds must order correctly."""

    async def go():
        base = datetime(2030, 1, 1, tzinfo=timezone.utc)
        async with TaskStore(db) as s:
            await s.add("whole", due_at=base)
            await s.add("fraction", due_at=base + timedelta(milliseconds=500))
            now = base + timedelta(milliseconds=100)
            assert [t.title for t in await s.list(overdue=True, now=now)] == ["whole"]

    run(go())


def test_store_requires_open():
    with pytest.raises(RuntimeError):
        TaskStore("x.db").db


def test_task_is_overdue():
    past = NOW - timedelta(hours=1)
    base = dict(id=1, title="t", created_at=NOW)
    assert Task(**base, due_at=past).is_overdue()
    assert not Task(**base, due_at=past, done=True).is_overdue()
    assert not Task(**base).is_overdue()
    assert not Task(**base, due_at=NOW + timedelta(hours=1)).is_overdue()
