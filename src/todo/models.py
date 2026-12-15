from __future__ import annotations

from datetime import datetime, timezone

from pydantic import BaseModel, Field, field_validator


def ensure_utc(value: datetime) -> datetime:
    """Return *value* as an aware UTC datetime.

    Naive datetimes are interpreted as local time.
    """
    if value.tzinfo is None:
        value = value.astimezone()  # attach the local timezone
    return value.astimezone(timezone.utc)


class Task(BaseModel):
    id: int
    title: str = Field(min_length=1)
    done: bool = False
    created_at: datetime
    due_at: datetime | None = None

    @field_validator("created_at", "due_at")
    @classmethod
    def _normalize(cls, value: datetime | None) -> datetime | None:
        return None if value is None else ensure_utc(value)

    def is_overdue(self, now: datetime | None = None) -> bool:
        """True if the task is not done and its due time has passed."""
        if self.done or self.due_at is None:
            return False
        return self.due_at < ensure_utc(now or datetime.now(timezone.utc))
