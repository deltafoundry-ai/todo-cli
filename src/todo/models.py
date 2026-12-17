"""The Task model and the aware-UTC datetime helper."""

from __future__ import annotations

from datetime import datetime, timezone

from pydantic import BaseModel, field_validator


def ensure_utc(value: datetime) -> datetime:
    """Return ``value`` as an aware UTC datetime; naive values are read as local time."""
    if value.tzinfo is None or value.utcoffset() is None:
        value = value.astimezone()
    return value.astimezone(timezone.utc)


class Task(BaseModel):
    id: int
    title: str
    done: bool = False
    created_at: datetime
    due_at: datetime | None = None

    @field_validator("created_at", "due_at")
    @classmethod
    def _to_utc(cls, value: datetime | None) -> datetime | None:
        if value is None:
            return None
        return ensure_utc(value)

    @field_validator("title")
    @classmethod
    def _title_not_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("title must not be empty")
        return value

    def is_overdue(self, now: datetime | None = None) -> bool:
        if self.done or self.due_at is None:
            return False
        current = datetime.now(timezone.utc) if now is None else ensure_utc(now)
        return self.due_at < current
