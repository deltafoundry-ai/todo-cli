import asyncio
import functools
import inspect
import re
import sqlite3
import threading
import time
from datetime import datetime, timedelta, timezone

import aiosqlite
import aiosqlite.core
import pytest
from pydantic import ValidationError

from todo.storage import TaskStore

UTC = timezone.utc
PLUS2 = timezone(timedelta(hours=2))
NOT_OPEN = "TaskStore is not open; use 'async with'"


@pytest.fixture
def fixed_zone(monkeypatch):
    monkeypatch.setenv("TZ", "Etc/GMT-2")
    time.tzset()
    yield
    monkeypatch.undo()
    time.tzset()


@pytest.fixture
def slow_worker(monkeypatch):
    original = aiosqlite.core._connection_worker_thread

    class SlowQueue:
        def __init__(self, q):
            self._q = q
            self._first = True

        def get(self):
            if not self._first:
                time.sleep(0.3)
            self._first = False
            return self._q.get()

    def patched(tx):
        original(SlowQueue(tx))

    monkeypatch.setattr(aiosqlite.core, "_connection_worker_thread", patched)


def only_main_thread():
    return [t for t in threading.enumerate() if t is not threading.main_thread()] == []


def sync(fn):
    """Run an async test body under asyncio.run (no async pytest plugin is installed)."""
    sig = inspect.signature(fn)
    wants_store = "store" in sig.parameters

    @functools.wraps(fn)
    def wrapper(*args, **kwargs):
        async def go():
            if wants_store:
                async with TaskStore(":memory:") as store:
                    await fn(*args, store=store, **kwargs)
            else:
                await fn(*args, **kwargs)

        asyncio.run(go())

    wrapper.__signature__ = sig.replace(
        parameters=[p for n, p in sig.parameters.items() if n != "store"]
    )
    return wrapper


@sync
async def test_add_blank_rejected(store):
    for title in ("", "   "):
        with pytest.raises(ValidationError):
            await store.add(title)
    assert await store.list() == []


@sync
async def test_ids_not_reused(store):
    await store.add("a")
    await store.add("b")
    assert await store.remove(2) is True
    assert (await store.add("c")).id == 3


@sync
async def test_add_and_get(store):
    t = await store.add("buy milk")
    assert t.id == 1 and t.title == "buy milk"
    assert t.done is False and t.due_at is None
    assert abs(datetime.now(UTC) - t.created_at) < timedelta(seconds=5)
    assert await store.get(1) == t
    assert await store.get(99) is None


@sync
async def test_persists_across_stores(tmp_path):
    path = tmp_path / "t.db"
    due = datetime(2030, 1, 1, tzinfo=UTC)
    async with TaskStore(path) as s:
        await s.add("x", due)
    async with TaskStore(path) as s:
        tasks = await s.list()
    assert [(t.title, t.due_at) for t in tasks] == [("x", due)]


@sync
async def test_due_time_zones(store, fixed_zone):
    aware = datetime(2030, 1, 1, 12, tzinfo=PLUS2)
    t = await store.add("a", aware)
    got = (await store.get(t.id)).due_at
    assert got == aware and got.utcoffset() == timedelta(0)
    t = await store.add("b", datetime(2030, 1, 1, 12, 0))
    assert (await store.get(t.id)).due_at == datetime(2030, 1, 1, 10, tzinfo=UTC)


@sync
async def test_overdue_boundaries(store):
    base = datetime(2030, 1, 1, tzinfo=UTC)
    await store.add("a", base)
    await store.add("b", base + timedelta(milliseconds=500))
    now = base + timedelta(milliseconds=100)
    assert [t.id for t in await store.list(overdue=True, now=now)] == [1]
    assert await store.list(overdue=True, now=base) == []
    assert [
        t.id for t in await store.list(overdue=True, now=now.astimezone(PLUS2))
    ] == [1]


@sync
async def test_raw_storage_format(store):
    await store.add("a", datetime(2030, 1, 1, tzinfo=UTC))
    async with store.db.execute("SELECT due_at, created_at FROM tasks") as cur:
        row = await cur.fetchone()
    assert row["due_at"] == "2030-01-01T00:00:00.000000+00:00"
    assert re.match(r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{6}\+00:00$", row["created_at"])


@sync
async def test_overdue_ordering(store):
    now = datetime.now(UTC)
    day = timedelta(days=1)
    await store.add("1")
    await store.add("2", now - day)
    await store.add("3", now + day)
    await store.add("4", now - day)
    await store.mark_done(4)
    await store.add("5", now - 31 * day)
    same = now - 3 * day
    await store.add("6", same)
    await store.add("7", same)
    assert [t.id for t in await store.list()] == [1, 2, 3, 4, 5, 6, 7]
    assert [t.id for t in await store.list(overdue=True)] == [5, 6, 7, 2]


@sync
async def test_overdue_default_now(store, fixed_zone):
    now = datetime.now(UTC)
    await store.add("past", now - timedelta(minutes=1))
    await store.add("future", now + timedelta(hours=1))
    assert [t.title for t in await store.list(overdue=True)] == ["past"]


@sync
async def test_mark_done(store):
    await store.add("a")
    assert (await store.mark_done(1)).done is True
    assert (await store.get(1)).done is True
    assert (await store.mark_done(1)).done is True
    assert await store.mark_done(42) is None


@sync
async def test_remove(store):
    await store.add("a")
    assert await store.remove(1) is True
    assert await store.remove(1) is False
    assert await store.list() == []


@sync
async def test_db_not_open(tmp_path):
    s = TaskStore(tmp_path / "a.db")
    with pytest.raises(RuntimeError) as e:
        s.db
    assert str(e.value) == NOT_OPEN
    async with s:
        pass
    with pytest.raises(RuntimeError) as e:
        s.db
    assert str(e.value) == NOT_OPEN
    with pytest.raises(KeyError):
        async with s:
            raise KeyError("boom")
    with pytest.raises(RuntimeError) as e:
        s.db
    assert str(e.value) == NOT_OPEN


def test_failed_open_leaves_no_thread(tmp_path, slow_worker):
    async def go():
        async with TaskStore(tmp_path / "nope" / "x.db"):
            pass

    with pytest.raises(sqlite3.Error):
        asyncio.run(go())
    assert only_main_thread()


def test_corrupt_file_leaves_no_thread(tmp_path):
    bad = tmp_path / "bad.db"
    bad.write_text("not a database\n")

    async def go():
        async with TaskStore(bad):
            pass

    with pytest.raises(sqlite3.DatabaseError):
        asyncio.run(go())
    assert only_main_thread()


def test_cancelled_open_leaves_no_thread(tmp_path, slow_worker):
    async def go():
        async def opener():
            async with TaskStore(tmp_path / "x.db"):
                pass

        task = asyncio.create_task(opener())
        await asyncio.sleep(0.05)
        task.cancel()
        await task

    with pytest.raises(asyncio.CancelledError):
        asyncio.run(go())
    assert only_main_thread()
