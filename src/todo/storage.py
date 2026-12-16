"""Asynchronous SQLite-backed task storage."""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

import aiosqlite

from todo.models import Task, ensure_utc

SCHEMA = """
CREATE TABLE IF NOT EXISTS tasks (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    title      TEXT    NOT NULL,
    done       INTEGER NOT NULL DEFAULT 0,
    created_at TEXT    NOT NULL,
    due_at     TEXT
)
"""

_FORMAT = "%Y-%m-%dT%H:%M:%S.%f+00:00"


def _format(value: datetime) -> str:
    return ensure_utc(value).strftime(_FORMAT)


def _to_task(row: aiosqlite.Row) -> Task:
    return Task(
        id=row["id"],
        title=row["title"],
        done=bool(row["done"]),
        created_at=datetime.fromisoformat(row["created_at"]),
        due_at=datetime.fromisoformat(row["due_at"]) if row["due_at"] is not None else None,
    )


class TaskStore:
    def __init__(self, path: str | Path) -> None:
        self._path = path
        self._db: aiosqlite.Connection | None = None

    async def __aenter__(self) -> TaskStore:
        db = await aiosqlite.connect(str(self._path))
        try:
            db.row_factory = aiosqlite.Row
            await db.execute(SCHEMA)
            await db.commit()
        except BaseException:
            await db.close()
            raise
        self._db = db
        return self

    async def __aexit__(self, exc_type, exc, tb) -> None:
        db, self._db = self._db, None
        if db is not None:
            await db.close()

    @property
    def db(self) -> aiosqlite.Connection:
        if self._db is None:
            raise RuntimeError("TaskStore is not open; use 'async with'")
        return self._db

    async def _fetch(self, task_id: int) -> Task | None:
        async with self.db.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)) as cur:
            row = await cur.fetchone()
        return _to_task(row) if row is not None else None

    async def add(self, title: str, due_at: datetime | None = None) -> Task:
        created_at = datetime.now(timezone.utc)
        task = Task(id=0, title=title, created_at=created_at, due_at=due_at)
        cur = await self.db.execute(
            "INSERT INTO tasks (title, done, created_at, due_at) VALUES (?, 0, ?, ?)",
            (
                task.title,
                _format(task.created_at),
                _format(task.due_at) if task.due_at is not None else None,
            ),
        )
        task_id = cur.lastrowid
        await cur.close()
        await self.db.commit()
        stored = await self._fetch(task_id)
        assert stored is not None
        return stored

    async def get(self, task_id: int) -> Task | None:
        return await self._fetch(task_id)

    async def list(self, overdue: bool = False, now: datetime | None = None) -> list[Task]:
        if overdue:
            if now is None:
                now = datetime.now(timezone.utc)
            sql = (
                "SELECT * FROM tasks WHERE done = 0 AND due_at IS NOT NULL AND due_at < ? "
                "ORDER BY due_at, id"
            )
            params: tuple = (_format(now),)
        else:
            sql = "SELECT * FROM tasks ORDER BY id"
            params = ()
        async with self.db.execute(sql, params) as cur:
            rows = await cur.fetchall()
        return [_to_task(row) for row in rows]

    async def mark_done(self, task_id: int) -> Task | None:
        await self.db.execute("UPDATE tasks SET done = 1 WHERE id = ?", (task_id,))
        await self.db.commit()
        return await self._fetch(task_id)

    async def remove(self, task_id: int) -> bool:
        cur = await self.db.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        deleted = cur.rowcount > 0
        await cur.close()
        await self.db.commit()
        return deleted
