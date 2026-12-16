### Milestone 1: Package, Model and Storage

**Objective:**
Establish the project packaging configuration, implement the core `Task` data model with timezone-aware validation, and build the asynchronous SQLite `TaskStore` repository layer with complete test coverage.

**Strategic Context:**
*   **Current State:** The repository baseline contains project template scaffolding without package definition, models, or storage implementation.
*   **Target State:** An installable `todo` package defining `ensure_utc`, `Task`, and async `TaskStore`, fully verified against unit and integration tests asserting RFC-compliant UTC timestamps, SQLite `AUTOINCREMENT` behavior, lifecycle-safe connection closing, and validation constraints.

---

### Specification: Package Configuration and Entry Point
**Target File(s):** `pyproject.toml`, `src/todo/__init__.py`

*   **Requirements:**
    *   `pyproject.toml` is already in the tree in its prescribed form. Leave it byte for byte as it is, `version` included: do not rewrite, reformat or re-declare it. Do not modify `README.md`.
    *   `src/todo/__init__.py` must be exactly:
        ```python
        """A small command-line to-do list backed by SQLite."""

        from importlib.metadata import version

        __version__ = version("todo")
        ```
*   **Architecture Notes:**
    *   Keeps package layout compliant with the standard `src/` hierarchy. `src/todo/` must contain only the prescribed modules (`__init__.py`, `models.py`, `storage.py`, and later in M2 `cli.py` and `__main__.py`). No auxiliary or extraneous modules may be added.

---

### Specification: Task Model and Timezone Normalization
**Target File(s):** `src/todo/models.py`

*   **Requirements:**
    *   `ensure_utc(value: datetime) -> datetime`:
        *   Converts any datetime input into an aware UTC datetime object (`utcoffset() == timedelta(0)`).
        *   If `value` is naive (no timezone info), interpret it as local time using `value.astimezone()` before converting to UTC.
        *   If `value` is already timezone-aware, convert the instant to UTC.
    *   `class Task(pydantic.BaseModel)`:
        *   Fields:
            *   `id`: `int` (required)
            *   `title`: `str` (required)
            *   `done`: `bool = False`
            *   `created_at`: `datetime` (required, no default factory or value; instantiating without `created_at` must raise `pydantic.ValidationError`)
            *   `due_at`: `datetime | None = None`
        *   Validators:
            *   A `field_validator` on `created_at` and `due_at` that executes `ensure_utc` on every value that is not `None`, ensuring all stored datetimes on the model are aware UTC datetimes.
            *   A `field_validator` on `title` that checks `title.strip()`. If `title.strip()` is empty (`""`, `"   "`, `"\t\n"`), raise `ValueError`, resulting in a `pydantic.ValidationError`. A valid title must be stored unstripped (e.g., `" a "` remains `" a "`).
        *   Methods:
            *   `is_overdue(self, now: datetime | None = None) -> bool`:
                *   Returns `False` if `self.done is True` or if `self.due_at is None`.
                *   Otherwise, returns `self.due_at < ensure_utc(now)` where `now` defaults to the current UTC datetime when omitted or `None`.
*   **Architecture Notes:**
    *   Ensures consistent internal UTC representation across all temporal comparisons and model boundaries.

---

### Specification: Asynchronous Task Storage
**Target File(s):** `src/todo/storage.py`

*   **Requirements:**
    *   **Database Schema:** Executed on connection initialization using `CREATE TABLE IF NOT EXISTS tasks`:
        ```sql
        CREATE TABLE IF NOT EXISTS tasks (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            title      TEXT    NOT NULL,
            done       INTEGER NOT NULL DEFAULT 0,
            created_at TEXT    NOT NULL,
            due_at     TEXT
        )
        ```
    *   **Datetime Storage Format:**
        *   Every datetime (`created_at`, `due_at`) is persisted as an ISO-8601 string formatted strictly with six fractional digits and UTC offset: `%Y-%m-%dT%H:%M:%S.%f+00:00`.
        *   Fractional digits must never be truncated or omitted (e.g., `2030-01-01T00:00:00.000000+00:00`).
        *   Read back into Python via `datetime.fromisoformat`.
        *   The boolean `done` field is stored as an integer (`0` or `1`).
    *   **`TaskStore(path: str | Path)` Class:**
        *   Implements an asynchronous context manager (`__aenter__` / `__aexit__`).
        *   `__aenter__`: Opens a connection using `aiosqlite.connect(str(path))`, assigns `row_factory = aiosqlite.Row`, executes the schema creation script, commits, and returns `self`.
        *   `__aexit__`: Closes the underlying connection and clears its internal reference under all circumstances (normal exit or exception exit).
        *   `db` property:
            *   Returns the active connection when open.
            *   When closed or not opened, raises `RuntimeError("TaskStore is not open; use 'async with'")`.
    *   **Methods (all `async`):**
        *   Every method that modifies data must `commit()` before returning.
        *   `add(title: str, due_at: datetime | None = None) -> Task`:
            *   Constructs a `Task` instance (with dummy `id=0`, `created_at=current_utc_time`, `done=False`) before running any SQL query. If validation fails (e.g. blank title), `pydantic.ValidationError` propagates immediately and no SQL statement is executed.
            *   Inserts the record into SQLite (`title`, `done=0`, formatted `created_at`, and formatted `due_at` if provided).
            *   Retrieves and returns the persisted task constructed directly from the written database row (using the SQLite `lastrowid`).
        *   `get(task_id: int) -> Task | None`:
            *   Queries SQLite for task matching `id = task_id`. Returns hydrated `Task` or `None` if not found.
        *   `list(overdue: bool = False, now: datetime | None = None) -> list[Task]`:
            *   When `overdue=False`, returns all tasks ordered by `id ASC`.
            *   When `overdue=True`, queries tasks where `done = 0 AND due_at IS NOT NULL AND due_at < :now_str`, ordered by `due_at ASC, id ASC`.
            *   The overdue comparison MUST be performed in SQL text comparison using `now` formatted with `%Y-%m-%dT%H:%M:%S.%f+00:00` (converting `now` to aware UTC via `ensure_utc` first; defaulting to current UTC instant when `now` is `None`).
        *   `mark_done(task_id: int) -> Task | None`:
            *   Updates `done = 1` for `id = task_id`.
            *   Returns the updated `Task` if found. Returns `None` if no row exists with `task_id`.
            *   Calling `mark_done` on an already completed task leaves it done and returns the task.
        *   `remove(task_id: int) -> bool`:
            *   Deletes task matching `id = task_id`.
            *   Returns `True` if a row was deleted (`cursor.rowcount > 0`), or `False` if no row existed with that id.
    *   **Primary Key Invariant:**
        *   Uses `INTEGER PRIMARY KEY AUTOINCREMENT`. Deleted task ids are never reused.
*   **Architecture Notes:**
    *   Maintains atomic isolation: connection lifecycle is strictly tied to `async with TaskStore(...)`.

---

### Specification: Test Suite and Test Environment Fixtures
**Target File(s):** `tests/test_models.py`, `tests/test_storage.py`

*   **Requirements:**
    *   **Isolation & Storage Invariant:** Tests must open SQLite connections using `":memory:"` or temporary files under `tmp_path`. No `todo.db` file may be left in the working directory.
    *   **Timezone Fixture Invariant:** Any test asserting local timezone translation must use a fixture that strictly performs:
        ```python
        @pytest.fixture
        def fixed_zone(monkeypatch):
            monkeypatch.setenv("TZ", "Etc/GMT-2")
            time.tzset()
            yield
            monkeypatch.undo()
            time.tzset()
        ```
        In `Etc/GMT-2` (UTC+2, no daylight saving), naive `2030-01-01T12:00` converts to `2030-01-01T10:00Z`.

---

### Binary Prohibitions & Anti-Patterns
*   **A blank title:** A title consisting of only whitespace (`""`, `"   "`, `"\t\n"`) MUST be rejected with `pydantic.ValidationError`.
*   **A row written for an invalid task:** `add` MUST validate the title and parameters before executing any SQL statement; no row is written on invalid input.
*   **A reused id:** Ids MUST be generated via SQLite `AUTOINCREMENT` and never recycled after deletion.
*   **Stored datetimes in another form:** Every stored datetime string MUST strictly match `%Y-%m-%dT%H:%M:%S.%f+00:00` with exactly six fractional digits and `+00:00` suffix. It must never drop fractional seconds.
*   **A store usable after it closes:** `store.db` MUST raise `RuntimeError("TaskStore is not open; use 'async with'")` whenever the store is accessed outside an active `async with` block, whether exited normally or by exception.
*   **A module beyond the prescribed layout:** `src/todo/` must hold only `__init__.py`, `models.py`, `storage.py` (and in M2 `cli.py`, `__main__.py`). No extra utility or helper modules.

---

**Acceptance Criteria:**

Automated test verification must assert the exact 16 acceptance criteria for models and storage:

1.  In the fixed zone (`Etc/GMT-2`), `ensure_utc` returns an aware datetime with `utcoffset() == timedelta(0)`: for an aware input at `+02:00`, the same instant; for the naive `2030-01-01T12:00`, exactly `2030-01-01T10:00Z`.
2.  In the fixed zone (`Etc/GMT-2`), `Task.is_overdue()` (with no `now`) is `True` for a task due an hour ago, and `False` for the same task done, for a task with no due time, and for a task due an hour from now.
3.  `Task(id=1, title=…, created_at=…)` raises `pydantic.ValidationError` for each of the titles `""`, `"   "` and `"\t\n"`; with the title `" a "` it is valid and its `title` is `" a "`.
4.  `Task(id=1, title="t")`, with no `created_at`, raises `pydantic.ValidationError`.
5.  `add("")` and `add("   ")` each raise `pydantic.ValidationError`, and `list()` afterwards is `[]`.
6.  After adding `a` and `b` and removing task `2`, adding `c` returns id `3`.
7.  `add("buy milk")` returns id `1`, the title, `done is False`, `due_at is None`, and a `created_at` within five seconds of now; `get(1)` equals it; `get(99) is None`.
8.  A task added through one `TaskStore` on a `tmp_path` file is listed, with its title and due time, through a second `TaskStore` opened on the same file after the first was closed.
9.  In the fixed zone (`Etc/GMT-2`), a due time at `+02:00` reads back equal to the input with a UTC offset of zero, and the naive due time `2030-01-01T12:00` reads back as exactly `2030-01-01T10:00Z`.
10. With due times `base` and `base + 500 ms`, `list(overdue=True, now=base + 100 ms)` returns only the first; `list(overdue=True, now=base)` returns neither, since a task due exactly at `now` is not overdue; and `now` given as the instant `base + 100 ms` at `+02:00` returns only the first.
11. After adding a task due `2030-01-01T00:00:00Z`, `SELECT due_at, created_at FROM tasks` through `store.db` returns a `due_at` of exactly `2030-01-01T00:00:00.000000+00:00`, and a `created_at` that matches `^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{6}\+00:00$`.
12. Of seven tasks — no due time; due yesterday; due tomorrow; due yesterday and done; due 31 days ago; and two due at the same instant three days ago — `list()` returns ids `[1, 2, 3, 4, 5, 6, 7]` and `list(overdue=True)` returns `[5, 6, 7, 2]`.
13. In the fixed zone (`Etc/GMT-2`), with no `now` given, `list(overdue=True)` includes a task due one minute ago and leaves out a task due one hour from now.
14. `mark_done(1)` returns the task with `done is True`, `get(1).done is True`, `mark_done(1)` again returns it done, and `mark_done(42) is None`.
15. `remove(1)` is `True`, a second `remove(1)` is `False`, and `list()` is then `[]`.
16. `TaskStore(path).db` raises `RuntimeError("TaskStore is not open; use 'async with'")`, compared by type and message, on a store that was never opened, after its `async with` block exits normally, and after its `async with` block exits by an exception raised inside it.

**Verification:**
*   **Goal:** Execute the model and storage test suites to verify package installation, model constraints, timezone handling, and asynchronous SQLite storage behavior.
*   **Success Criteria:**
    *   `tests/test_models.py` passes all test cases (covering Acceptance Criteria #1 through #4).
    *   `tests/test_storage.py` passes all test cases (covering Acceptance Criteria #5 through #16).
    *   No test creates or leaves `todo.db` in the workspace root.
    *   All tests complete successfully within the configured 20-second timeout.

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
   *Must-carry:* `mark_done` on a task already done returns it, still done; `remove` returns `bool`.
   *Must-carry:* the build does not edit `README.md` or `pyproject.toml`: both stay byte for byte as
   the tree holds them, `version` included.
   *Must-carry:* `src/todo/__init__.py` is exactly five lines:
   `"""A small command-line to-do list backed by SQLite."""`, an empty line,
   `from importlib.metadata import version`, an empty line, and `__version__ = version("todo")`.
   **Budget:** ~180 lines, ~200s.
