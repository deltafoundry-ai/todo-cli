"""Asynchronous SQLite storage for tasks."""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import aiosqlite

from todo.models import Task, ensure_utc

_DT_FORMAT = "%Y-%m-%dT%H:%M:%S.%f+00:00"

_SCHEMA = """
CREATE TABLE IF NOT EXISTS tasks (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    title      TEXT    NOT NULL,
    done       INTEGER NOT NULL DEFAULT 0,
    created_at TEXT    NOT NULL,
    due_at     TEXT
)
"""


def _format_dt(value: datetime) -> str:
    return ensure_utc(value).strftime(_DT_FORMAT)


def _row_to_task(row: aiosqlite.Row) -> Task:
    due = row["due_at"]
    return Task(
        id=row["id"],
        title=row["title"],
        done=bool(row["done"]),
        created_at=datetime.fromisoformat(row["created_at"]),
        due_at=datetime.fromisoformat(due) if due is not None else None,
    )


class TaskStore:
    def __init__(self, path: str | Path) -> None:
        self._path = path
        self._db: aiosqlite.Connection | None = None

    async def __aenter__(self) -> TaskStore:
        db = await aiosqlite.connect(str(self._path))
        try:
            db.row_factory = aiosqlite.Row
            await db.execute(_SCHEMA)
            await db.commit()
        except BaseException:
            await db.close()
            raise
        self._db = db
        return self

    async def __aexit__(self, exc_type: Any, exc: Any, tb: Any) -> None:
        db, self._db = self._db, None
        if db is not None:
            await db.close()

    @property
    def db(self) -> aiosqlite.Connection:
        if self._db is None:
            raise RuntimeError("TaskStore is not open; use 'async with'")
        return self._db

    async def add(self, title: str, due_at: datetime | None = None) -> Task:
        candidate = Task(
            id=0,
            title=title,
            done=False,
            created_at=datetime.now(timezone.utc),
            due_at=due_at,
        )
        cursor = await self.db.execute(
            "INSERT INTO tasks (title, done, created_at, due_at) VALUES (?, 0, ?, ?)",
            (
                candidate.title,
                _format_dt(candidate.created_at),
                _format_dt(candidate.due_at) if candidate.due_at is not None else None,
            ),
        )
        task_id = cursor.lastrowid
        await self.db.commit()
        task = await self.get(task_id)
        assert task is not None
        return task

    async def get(self, task_id: int) -> Task | None:
        async with self.db.execute(
            "SELECT * FROM tasks WHERE id = ?", (task_id,)
        ) as cursor:
            row = await cursor.fetchone()
        return _row_to_task(row) if row is not None else None

    async def list(
        self, overdue: bool = False, now: datetime | None = None
    ) -> list[Task]:
        if overdue:
            if now is None:
                now = datetime.now(timezone.utc)
            query = (
                "SELECT * FROM tasks WHERE done = 0 AND due_at IS NOT NULL "
                "AND due_at < ? ORDER BY due_at ASC, id ASC"
            )
            params: tuple[Any, ...] = (_format_dt(now),)
        else:
            query = "SELECT * FROM tasks ORDER BY id ASC"
            params = ()
        async with self.db.execute(query, params) as cursor:
            rows = await cursor.fetchall()
        return [_row_to_task(row) for row in rows]

    async def mark_done(self, task_id: int) -> Task | None:
        await self.db.execute("UPDATE tasks SET done = 1 WHERE id = ?", (task_id,))
        await self.db.commit()
        return await self.get(task_id)

    async def remove(self, task_id: int) -> bool:
        cursor = await self.db.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        deleted = cursor.rowcount > 0
        await self.db.commit()
        return deleted
