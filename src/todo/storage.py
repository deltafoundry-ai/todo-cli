from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from types import TracebackType

import aiosqlite

from .models import Task, ensure_utc

SCHEMA = """
CREATE TABLE IF NOT EXISTS tasks (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    title      TEXT    NOT NULL,
    done       INTEGER NOT NULL DEFAULT 0,
    created_at TEXT    NOT NULL,
    due_at     TEXT
)
"""


def _to_db(value: datetime) -> str:
    # Fixed-width UTC text, so SQL string comparison matches time order.
    return ensure_utc(value).strftime("%Y-%m-%dT%H:%M:%S.%f+00:00")


def _row_to_task(row: aiosqlite.Row) -> Task:
    return Task(
        id=row["id"],
        title=row["title"],
        done=bool(row["done"]),
        created_at=datetime.fromisoformat(row["created_at"]),
        due_at=datetime.fromisoformat(row["due_at"]) if row["due_at"] else None,
    )


class TaskStore:
    """Async SQLite-backed task storage. Use as an async context manager."""

    def __init__(self, path: str | Path) -> None:
        self.path = str(path)
        self._db: aiosqlite.Connection | None = None

    async def __aenter__(self) -> TaskStore:
        self._db = await aiosqlite.connect(self.path)
        self._db.row_factory = aiosqlite.Row
        await self._db.execute(SCHEMA)
        await self._db.commit()
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        if self._db is not None:
            await self._db.close()
            self._db = None

    @property
    def db(self) -> aiosqlite.Connection:
        if self._db is None:
            raise RuntimeError("TaskStore is not open; use 'async with'")
        return self._db

    async def add(self, title: str, due_at: datetime | None = None) -> Task:
        now = datetime.now(timezone.utc)
        # Validate through the model first, so bad input never reaches the DB.
        Task(id=0, title=title, created_at=now, due_at=due_at)
        cur = await self.db.execute(
            "INSERT INTO tasks (title, done, created_at, due_at) VALUES (?, 0, ?, ?)",
            (title, _to_db(now), _to_db(due_at) if due_at else None),
        )
        await self.db.commit()
        task = await self.get(cur.lastrowid)
        assert task is not None
        return task

    async def get(self, task_id: int) -> Task | None:
        async with self.db.execute(
            "SELECT * FROM tasks WHERE id = ?", (task_id,)
        ) as cur:
            row = await cur.fetchone()
        return _row_to_task(row) if row else None

    async def list(
        self, overdue: bool = False, now: datetime | None = None
    ) -> list[Task]:
        if overdue:
            query = (
                "SELECT * FROM tasks WHERE done = 0 AND due_at IS NOT NULL "
                "AND due_at < ? ORDER BY due_at, id"
            )
            params: tuple = (_to_db(now or datetime.now(timezone.utc)),)
        else:
            query, params = "SELECT * FROM tasks ORDER BY id", ()
        async with self.db.execute(query, params) as cur:
            rows = await cur.fetchall()
        return [_row_to_task(r) for r in rows]

    async def mark_done(self, task_id: int) -> Task | None:
        cur = await self.db.execute(
            "UPDATE tasks SET done = 1 WHERE id = ?", (task_id,)
        )
        await self.db.commit()
        return await self.get(task_id) if cur.rowcount else None

    async def remove(self, task_id: int) -> bool:
        cur = await self.db.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        await self.db.commit()
        return cur.rowcount > 0
