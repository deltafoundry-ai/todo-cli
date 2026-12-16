"""Asynchronous SQLite storage for tasks."""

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


def _fmt(value: datetime) -> str:
    return ensure_utc(value).strftime(_FORMAT)


def _to_task(row: aiosqlite.Row) -> Task:
    return Task(
        id=row["id"],
        title=row["title"],
        done=bool(row["done"]),
        created_at=datetime.fromisoformat(row["created_at"]),
        due_at=None if row["due_at"] is None else datetime.fromisoformat(row["due_at"]),
    )


class TaskStore:
    def __init__(self, path: str | Path) -> None:
        self._path = path
        self._db: aiosqlite.Connection | None = None

    async def __aenter__(self) -> "TaskStore":
        conn = await aiosqlite.connect(str(self._path))
        try:
            conn.row_factory = aiosqlite.Row
            await conn.execute(SCHEMA)
            await conn.commit()
        except BaseException:
            await conn.close()
            raise
        self._db = conn
        return self

    async def __aexit__(self, exc_type, exc, tb) -> None:
        conn, self._db = self._db, None
        if conn is not None:
            await conn.close()

    @property
    def db(self) -> aiosqlite.Connection:
        if self._db is None:
            raise RuntimeError("TaskStore is not open; use 'async with'")
        return self._db

    async def add(self, title: str, due_at: datetime | None = None) -> Task:
        created_at = datetime.now(timezone.utc)
        Task(id=0, title=title, created_at=created_at, due_at=due_at)
        cursor = await self.db.execute(
            "INSERT INTO tasks (title, done, created_at, due_at) VALUES (?, 0, ?, ?)",
            (title, _fmt(created_at), None if due_at is None else _fmt(due_at)),
        )
        task_id = cursor.lastrowid
        await cursor.close()
        await self.db.commit()
        task = await self.get(task_id)
        assert task is not None
        return task

    async def get(self, task_id: int) -> Task | None:
        async with self.db.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)) as cur:
            row = await cur.fetchone()
        return None if row is None else _to_task(row)

    async def list(self, overdue: bool = False, now: datetime | None = None) -> list[Task]:
        if overdue:
            if now is None:
                now = datetime.now(timezone.utc)
            sql = (
                "SELECT * FROM tasks WHERE done = 0 AND due_at IS NOT NULL AND due_at < ? "
                "ORDER BY due_at ASC, id ASC"
            )
            params: tuple = (_fmt(now),)
        else:
            sql = "SELECT * FROM tasks ORDER BY id ASC"
            params = ()
        async with self.db.execute(sql, params) as cur:
            rows = await cur.fetchall()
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
