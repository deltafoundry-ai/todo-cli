"""Asynchronous SQLite storage for tasks."""

from __future__ import annotations

import asyncio
import logging
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

import aiosqlite

from todo.models import Task, ensure_utc

logger = logging.getLogger(__name__)

SCHEMA = """
CREATE TABLE IF NOT EXISTS tasks (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    title      TEXT    NOT NULL,
    done       INTEGER NOT NULL DEFAULT 0,
    created_at TEXT    NOT NULL,
    due_at     TEXT
)
"""

_FMT = "%Y-%m-%dT%H:%M:%S.%f+00:00"


def _fmt(value: datetime) -> str:
    return ensure_utc(value).strftime(_FMT)


def _to_task(row: sqlite3.Row) -> Task:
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
        self._conn: aiosqlite.Connection | None = None

    @property
    def db(self) -> aiosqlite.Connection:
        if self._conn is None:
            raise RuntimeError("TaskStore is not open; use 'async with'")
        return self._conn

    async def __aenter__(self) -> TaskStore:
        connection: aiosqlite.Connection | None = None
        try:
            connection = aiosqlite.connect(str(self._path))
            await connection
            connection.row_factory = aiosqlite.Row
            await connection.execute(SCHEMA)
            await connection.commit()
        except BaseException:
            if connection is not None:
                try:
                    await connection.close()
                finally:
                    # The worker thread is started by awaiting the connection.
                    if connection._thread.is_alive():
                        await asyncio.to_thread(connection._thread.join, 5)
            raise
        self._conn = connection
        return self

    async def __aexit__(self, exc_type, exc, tb) -> None:
        connection, self._conn = self._conn, None
        if connection is not None:
            await connection.close()

    async def add(self, title: str, due_at: datetime | None = None) -> Task:
        candidate = Task(
            id=0, title=title, created_at=datetime.now(timezone.utc), due_at=due_at
        )
        cursor = await self.db.execute(
            "INSERT INTO tasks (title, done, created_at, due_at) VALUES (?, 0, ?, ?)",
            (
                candidate.title,
                _fmt(candidate.created_at),
                _fmt(candidate.due_at) if candidate.due_at is not None else None,
            ),
        )
        new_id = cursor.lastrowid
        await cursor.close()
        await self.db.commit()
        task = await self.get(new_id)
        assert task is not None
        return task

    async def get(self, task_id: int) -> Task | None:
        async with self.db.execute(
            "SELECT * FROM tasks WHERE id = ?", (task_id,)
        ) as cursor:
            row = await cursor.fetchone()
        return _to_task(row) if row is not None else None

    async def list(
        self, overdue: bool = False, now: datetime | None = None
    ) -> list[Task]:
        if overdue:
            now_str = _fmt(datetime.now(timezone.utc) if now is None else now)
            sql = (
                "SELECT * FROM tasks WHERE done = 0 AND due_at IS NOT NULL "
                "AND due_at < ? ORDER BY due_at ASC, id ASC"
            )
            params: tuple = (now_str,)
        else:
            sql = "SELECT * FROM tasks ORDER BY id ASC"
            params = ()
        async with self.db.execute(sql, params) as cursor:
            rows = await cursor.fetchall()
        return [_to_task(r) for r in rows]

    async def mark_done(self, task_id: int) -> Task | None:
        await self.db.execute("UPDATE tasks SET done = 1 WHERE id = ?", (task_id,))
        await self.db.commit()
        return await self.get(task_id)

    async def remove(self, task_id: int) -> bool:
        cursor = await self.db.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        deleted = cursor.rowcount > 0
        await cursor.close()
        await self.db.commit()
        return deleted
