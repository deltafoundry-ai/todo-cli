### Milestone 1: Package, Model and Storage

**Objective:**
Establish the foundation of the `todo` package by preserving package configuration, implementing package metadata, defining the Pydantic data model with strict timezone handling and validation, and constructing the asynchronous SQLite storage layer with thread-clean connection lifecycle management and automated tests.

**Strategic Context:**
*   **Current State:** Baseline repository holding `pyproject.toml` and baseline structure.
*   **Target State:** Working `todo` package containing `src/todo/__init__.py`, `src/todo/models.py`, `src/todo/storage.py`, and verified by exhaustive automated tests in `tests/test_models.py` and `tests/test_storage.py` covering Contract §7.1 #1–#16.

---

### Specification: Package Configuration & Metadata
**Target File(s):** `pyproject.toml`, `src/todo/__init__.py`

*   **Requirements:**
    *   `pyproject.toml` is in the tree before the build and MUST NOT be edited; it remains byte for byte as the tree holds it, `version` included.
    *   `src/todo/__init__.py` MUST be exactly five lines:
        ```python
        """A small command-line to-do list backed by SQLite."""

        from importlib.metadata import version

        __version__ = version("todo")
        ```
*   **Binary Prohibitions:**
    *   Do NOT modify `README.md` or `pyproject.toml`.
    *   Do NOT add extraneous modules to `src/todo/` beyond the prescribed layout.

---

### Specification: Task Model & Timezone Utilities
**Target File(s):** `src/todo/models.py`

*   **Requirements:**
    *   Implement `ensure_utc(value: datetime) -> datetime`:
        *   Converts `value` into an aware UTC datetime with `utcoffset() == timedelta(0)`.
        *   If `value` is naive, read it as local time via `value.astimezone()`, then convert to UTC.
        *   If `value` is aware, convert it to the identical UTC instant.
    *   Implement `class Task(pydantic.BaseModel)` with exactly these fields:
        | field | type | default |
        |---|---|---|
        | `id` | `int` | required |
        | `title` | `str` | required |
        | `done` | `bool` | `False` |
        | `created_at` | `datetime` | required |
        | `due_at` | `datetime \| None` | `None` |
    *   `created_at` is a required field with no default. Constructing `Task(id=1, title="t")` without `created_at` MUST raise `pydantic.ValidationError`.
    *   Add a `field_validator` on `created_at` and `due_at` (mode="before" or "after") that passes every non-`None` value through `ensure_utc`, ensuring both fields always hold aware UTC datetimes.
    *   Add a `field_validator` on `title` that checks `title.strip()`. If `title.strip()` is empty (such as `""`, `"   "`, `"\t\n"`), raise `ValueError`, causing `pydantic.ValidationError`. A valid title is stored as given without stripping (e.g. `" a "` remains `" a "`).
    *   Implement method `Task.is_overdue(self, now: datetime | None = None) -> bool`:
        *   Returns `False` if `self.done` is `True` or if `self.due_at` is `None`.
        *   Otherwise returns `self.due_at < ensure_utc(now)` where `now` defaults to current UTC time (`datetime.now(timezone.utc)`).
*   **Binary Prohibitions:**
    *   Do NOT permit blank or whitespace-only titles (`""`, `"   "`, `"\t\n"`).
    *   Do NOT strip whitespace from valid titles (`" a "` must not become `"a"`).
    *   Do NOT allow naive or non-UTC datetimes in `created_at` or `due_at`.

---

### Specification: Storage Layer
**Target File(s):** `src/todo/storage.py`

*   **Requirements:**
    *   **SQLite Schema:** Executed on every open:
        ```sql
        CREATE TABLE IF NOT EXISTS tasks (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            title      TEXT    NOT NULL,
            done       INTEGER NOT NULL DEFAULT 0,
            created_at TEXT    NOT NULL,
            due_at     TEXT
        )
        ```
    *   **Storage Representation:**
        *   `created_at` and `due_at` are stored as formatted text: `%Y-%m-%dT%H:%M:%S.%f+00:00`, always with exactly six fractional digits. Reading back uses `datetime.fromisoformat`.
        *   `done` is stored as integer `0` or `1`.
        *   Ids are generated via `INTEGER PRIMARY KEY AUTOINCREMENT` and MUST never be reused after deletion.
    *   **Class `TaskStore(path: str | Path)`:**
        *   Async context manager (`__aenter__` and `__aexit__`).
        *   `__aenter__`: Opens an `aiosqlite` connection to `str(path)`, sets `row_factory = aiosqlite.Row`, executes the schema, commits, and returns `self`.
        *   **Worker Thread Clean-up on Failure:** When opening the connection or initializing fails in `__aenter__`, `__aenter__` MUST re-raise only after the connection's `aiosqlite` worker thread (`_thread`) has ended, joined off the event loop (e.g., `await asyncio.to_thread(connection._thread.join, 5)`), ensuring no orphan worker thread remains alive.
        *   `__aexit__`: Closes the connection and clears it (`self._db = None`) on every exit path (both normal exit and exit via exception).
        *   **Property `db`:** Returns the active `aiosqlite.Connection`. If the store is not open or has exited, raises `RuntimeError("TaskStore is not open; use 'async with'")`.
    *   **Async Methods:**
        *   `async def add(self, title: str, due_at: datetime | None = None) -> Task`:
            *   Validates `title` and `due_at` by instantiating a `Task` before executing any SQL. If `Task` raises `pydantic.ValidationError`, it propagates immediately and no SQL row is written.
            *   Sets `created_at` to the current UTC time.
            *   Inserts row with `done = 0`, commits, and returns the task read back from the database.
        *   `async def get(self, task_id: int) -> Task | None`:
            *   Queries task by `id`. Returns reconstructed `Task` or `None` if not found.
        *   `async def list(self, overdue: bool = False, now: datetime | None = None) -> list[Task]`:
            *   When `overdue=False`: Returns all tasks ordered by `id ASC`.
            *   When `overdue=True`: Returns only tasks where `done = 0`, `due_at IS NOT NULL`, and `due_at < :now_str`, ordered by `due_at ASC, id ASC`. Comparison is performed directly in SQL against the `%Y-%m-%dT%H:%M:%S.%f+00:00` formatted text. `now` defaults to current UTC time.
        *   `async def mark_done(self, task_id: int) -> Task | None`:
            *   Sets `done = 1` for `task_id`, commits, and returns the updated `Task`. Returns `None` if no task exists with that id.
            *   Marking an already-completed task done again returns it, still done.
        *   `async def remove(self, task_id: int) -> bool`:
            *   Deletes task with `task_id`. Returns `True` if a row was deleted, `False` if none matched. Commits before returning.
*   **Binary Prohibitions:**
    *   Do NOT execute SQL before validating task fields in `add()`.
    *   Do NOT allow `TaskStore.db` to be accessible before `__aenter__` or after `__aexit__`.
    *   Do NOT reuse task IDs after row deletion (must use `AUTOINCREMENT`).
    *   Do NOT drop microseconds or omit the `+00:00` timezone offset in stored datetimes.

---

### Specification: Test Suite Implementation
**Target File(s):** `tests/test_models.py`, `tests/test_storage.py`

*   **Requirements:**
    *   Databases in tests MUST only be opened as `":memory:"` or as temporary files under pytest's `tmp_path`.
    *   Timezone-dependent tests MUST use a fixture implementing the prescribed setup/teardown:
        ```python
        @pytest.fixture
        def fixed_zone(monkeypatch):
            monkeypatch.setenv("TZ", "Etc/GMT-2")
            time.tzset()
            yield
            monkeypatch.undo()
            time.tzset()
        ```
    *   Verify all 16 acceptance criteria for models and storage.

---

**Acceptance Criteria:**

1.  In the fixed zone (`Etc/GMT-2`), `ensure_utc` returns an aware datetime with `utcoffset() == timedelta(0)`: for an aware input at `+02:00`, the same instant; for the naive `2030-01-01T12:00`, exactly `2030-01-01T10:00Z`. A `Task` constructed directly with `created_at` and `due_at` both given at `+02:00` holds each as the same instant with `utcoffset() == timedelta(0)`.
2.  In the fixed zone, `Task.is_overdue()` (with no `now`) is `True` for a task due an hour ago, and `False` for the same task done, for a task with no due time, and for a task due an hour from now. With `now` given, a task due at `d` has `is_overdue(now=d)` `False`, and `is_overdue(now=…)` `True` for the instant one microsecond after `d` given at `+02:00`.
3.  `Task(id=1, title=…, created_at=…)` raises `pydantic.ValidationError` for each of the titles `""`, `"   "` and `"\t\n"`; with the title `" a "` it is valid and its `title` is `" a "`.
4.  `Task(id=1, title="t")`, with no `created_at`, raises `pydantic.ValidationError`.
5.  `add("")` and `add("   ")` each raise `pydantic.ValidationError`, and `list()` afterwards is `[]`.
6.  After adding `a` and `b` and removing task `2`, adding `c` returns id `3`.
7.  `add("buy milk")` returns id `1`, the title, `done is False`, `due_at is None`, and a `created_at` within five seconds of now; `get(1)` equals it; `get(99) is None`.
8.  A task added through one `TaskStore` on a `tmp_path` file is listed, with its title and due time, through a second `TaskStore` opened on the same file after the first was closed.
9.  In the fixed zone, a due time at `+02:00` reads back equal to the input with a UTC offset of zero, and the naive due time `2030-01-01T12:00` reads back as exactly `2030-01-01T10:00Z`.
10. With due times `base` and `base + 500 ms`, `list(overdue=True, now=base + 100 ms)` returns only the first; `list(overdue=True, now=base)` returns neither, since a task due exactly at `now` is not overdue; and `now` given as the instant `base + 100 ms` at `+02:00` returns only the first.
11. After adding a task due `2030-01-01T00:00:00Z`, `SELECT due_at, created_at FROM tasks` through `store.db` returns a `due_at` of exactly `2030-01-01T00:00:00.000000+00:00`, and a `created_at` that matches `^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{6}\+00:00$`.
12. Of seven tasks — no due time; due yesterday; due tomorrow; due yesterday and done; due 31 days ago; and two due at the same instant three days ago — `list()` returns ids `[1, 2, 3, 4, 5, 6, 7]` and `list(overdue=True)` returns `[5, 6, 7, 2]`.
13. In the fixed zone, with no `now` given, `list(overdue=True)` includes a task due one minute ago and leaves out a task due one hour from now.
14. `mark_done(1)` returns the task with `done is True`, `get(1).done is True`, `mark_done(1)` again returns it done, and `mark_done(42) is None`.
15. `remove(1)` is `True`, a second `remove(1)` is `False`, and `list()` is then `[]`.
16. `TaskStore(path).db` raises `RuntimeError("TaskStore is not open; use 'async with'")`, compared by type and message, on a store that was never opened, after its `async with` block exits normally, and after its `async with` block exits by an exception raised inside it. With `aiosqlite.core._connection_worker_thread` patched so that its queue's `get` sleeps `0.3` s before returning each item after the first, `asyncio.run` of `async with TaskStore(<tmp_path>/nope/x.db)` raises `sqlite3.Error`, and when it has raised, no thread but the main thread is alive.

---

**Verification:**
*   **Goal:** Prove the data model, validation rules, timezone conversions, SQLite storage operations, and thread lifecycle invariants meet all requirements.
*   **Success Criteria:**
    *   `tests/test_models.py` passes all test cases corresponding to Acceptance Criteria #1 through #4.
    *   `tests/test_storage.py` passes all test cases corresponding to Acceptance Criteria #5 through #16.
    *   No test creates a persistent `todo.db` in the repository root.
    *   All test executions complete cleanly within the 20-second timeout.

## Carried from the directive

The text below is the directive's own, copied verbatim. Where it and the specification above differ, the text below governs. Each numbered case below is a test of every clause it states; a line above that names a case by number points to it and does not restate it.

1. **M1 - Package, Model and Storage (Covers Contract §4.1 + §4.2 + §4.3).**
   `pyproject.toml` as the tree holds it (§4.1);
   `src/todo/__init__.py` with `__version__ = version("todo")`; `src/todo/models.py`
   (`ensure_utc`, `Task`, `Task.is_overdue`); `src/todo/storage.py` (the schema, `TaskStore`).
   The extra is `dev`, holding `pytest>=7` and `pytest-timeout>=2`, and the pytest configuration
   has `addopts = "--timeout=20"`. Tests: `tests/test_models.py` and `tests/test_storage.py`,
   holding Contract §7.1 #1–#16.
   *Must-carry:* the stored datetime format is `%Y-%m-%dT%H:%M:%S.%f+00:00`, six fractional
   digits on every value, and `now` is compared in the same form; the overdue filter compares
   that text in SQL. REQUIRED tests, by property: a due time of `2030-01-01T00:00:00Z` is stored
   as exactly `2030-01-01T00:00:00.000000+00:00`, read raw through `store.db`; and with due times
   `base` and `base + 500 ms`, `list(overdue=True, now=base + 100 ms)` returns only the first,
   `now=base` returns neither (overdue is strictly `due_at < now`), and a `now` given at `+02:00`
   compares as its UTC instant. Overdue tasks due at the same instant list in id order.
   *Must-carry:* tests that depend on the local zone fix it with a fixture that runs
   `monkeypatch.setenv("TZ", "Etc/GMT-2")`, `time.tzset()`, `yield`, then `monkeypatch.undo()` and
   `time.tzset()` again, in that order, so no later test runs in the fixed zone. REQUIRED test, by
   property: there, the naive `2030-01-01T12:00` becomes exactly `2030-01-01T10:00Z`, through
   `ensure_utc` and through a stored due time.
   *Must-carry:* `created_at` is a required field with no default. REQUIRED test, by property:
   `Task(id=1, title="t")` raises `pydantic.ValidationError`.
   *Must-carry:* with no `now`, `list(overdue=True)` and `Task.is_overdue()` compare with the
   current UTC time. REQUIRED tests, by property, both in the fixed zone: a task due one minute ago
   is listed and one due in an hour is not; `is_overdue()` is `True` an hour after the due time and
   `False` an hour before it.
   *Must-carry:* a `field_validator` on `title` rejects a title whose `strip()` is empty; a valid
   title is stored unstripped. REQUIRED test, by property: `""`, `"   "` and `"\t\n"` each raise
   `pydantic.ValidationError`, and `" a "` is kept as `" a "`.
   *Must-carry:* `add` builds a `Task` before any SQL, so `add("")` and `add("   ")` raise
   `pydantic.ValidationError` and write no row. REQUIRED test, by property: after them, `list()` is
   `[]`.
   *Must-carry:* ids use `AUTOINCREMENT`. REQUIRED test, by property: after adding two tasks and
   removing id `2`, the next `add` returns id `3`.
   *Must-carry:* `__aexit__` closes and clears the connection on every exit path. REQUIRED test,
   by property: `.db` raises exactly `RuntimeError("TaskStore is not open; use 'async with'")` on a
   store never opened, after a normal exit and after an exit by exception.
   *Must-carry:* when opening the connection fails, `__aenter__` re-raises only after that
   connection's `aiosqlite` worker thread (`_thread`) has ended, joined off the event loop.
   REQUIRED test, by property: with aiosqlite's worker made to pause `0.3` s before each queue item
   after its first, a failed open raises `sqlite3.Error` and leaves no thread but the main thread
   alive.
   *Must-carry:* `mark_done` on a task already done returns it, still done; `remove` returns `bool`.
   *Must-carry:* the build does not edit `README.md` or `pyproject.toml`: both stay byte for byte as
   the tree holds them, `version` included.
   *Must-carry:* `src/todo/__init__.py` is exactly five lines:
   `"""A small command-line to-do list backed by SQLite."""`, an empty line,
   `from importlib.metadata import version`, an empty line, and `__version__ = version("todo")`.
   **Budget:** ~180 lines, ~200s.
