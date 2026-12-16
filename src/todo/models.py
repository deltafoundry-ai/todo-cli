"""The task model and timezone normalization."""

from __future__ import annotations

from datetime import datetime, timezone

from pydantic import BaseModel, field_validator


def ensure_utc(value: datetime) -> datetime:
    """Return ``value`` as an aware UTC datetime.

    A naive value is read as local time; an aware value keeps its instant.
    """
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
    def _normalize_datetime(cls, value: datetime | None) -> datetime | None:
        if value is None:
            return None
        return ensure_utc(value)

    @field_validator("title")
    @classmethod
    def _title_not_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("title must not be blank")
        return value

    def is_overdue(self, now: datetime | None = None) -> bool:
        if self.done or self.due_at is None:
            return False
        if now is None:
            now = datetime.now(timezone.utc)
        return self.due_at < ensure_utc(now)
