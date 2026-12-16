### Milestone 1: Package, Model and Storage

**Objective:**
Establish the foundation for the `todo` package by defining package metadata, the domain model with UTC-aware validation, and an asynchronous SQLite storage engine with rigorous datetime serialization and query semantics.

**Strategic Context:**
*   **Current State:** Baseline repository holding `pyproject.toml` and `README.md`.
*   **Target State:** Complete core data modeling (`ensure_utc`, `Task`), asynchronous persistence (`TaskStore`), package initialization exposing `__version__`, and verified test coverage across `tests/test_models.py` and `tests/test_storage.py` covering Contract §7.1 #1–#16.

---

### Specification: Package Setup and Baseline Preservation
**Target File(s):** `pyproject.toml`, `README.md`, `src/todo/__init__.py`

*   **Requirements:**
    *   `pyproject.toml` and `README.md` must NOT be edited: both remain byte-for-byte as the tree holds them, `version` included.
    *   `src/todo/__init__.py` must be created with exactly five lines:
        ```python
        """A small command-line to-do list backed by SQLite."""

        from importlib.metadata import version

        __version__ = version("todo")
        ```
*   **Prohibitions:**
    *   Do not add any additional modules to `src/todo/` during this milestone.
    *   Do not overwrite or reformat existing project configuration files.

---

### Specification: Task Domain Model
**Target File(s):** `src/todo/models.py`

*   **Requirements:**
    *   `ensure_utc(value: datetime) -> datetime`: Returns `value` as an aware UTC datetime with `utcoffset() == timedelta(0)`. A naive `value` must be read as local time using `value.astimezone()`, then converted to UTC.
    *   `class Task(pydantic.BaseModel)`: Must define exactly these fields:
        *   `id`: `int` (required)
        *   `title`: `str` (required)
        *   `done`: `bool` = `False`
        *   `created_at`: `datetime` (required, no default)
        *   `due_at`: `datetime | None` = `None`
    *   Field validation on `created_at` and `due_at`: One `field_validator` on both fields passes every value that is not `None` through `ensure_utc`, guaranteeing both hold aware UTC datetimes.
    *   Field validation on `title`: A `field_validator` on `title` must raise `ValueError` when `title.strip()` is empty (`""`, `"   "`, `"\t\n"`), causing `pydantic.ValidationError`. A valid title must be stored unstripped (as given, preserving leading/trailing whitespace).
    *   `Task.is_overdue(self, now: datetime | None = None) -> bool`:
        *   Returns `False` when `self.done` is `True` or when `self.due_at` is `None`.
        *   Otherwise returns `self.due_at < ensure_utc(now)`, where `now` defaults to the current UTC time (`datetime.now(timezone.utc)`).
*   **Binary Prohibitions:**
    *   A blank title or title containing only whitespace must not be permitted.
    *   A valid title must not be stripped or modified.
    *   `created_at` must not have a default value; constructing `Task(id=1, title="t")` without `created_at` must fail validation.

---

### Specification: Asynchronous Storage Engine
**Target File(s):** `src/todo/storage.py`

*   **Database Schema:**
    The SQLite schema must be executed on every open:
    ```sql
    CREATE TABLE IF NOT EXISTS tasks (
        id         INTEGER PRIMARY KEY AUTOINCREMENT,
        title      TEXT    NOT NULL,
        done       INTEGER NOT NULL DEFAULT 0,
        created_at TEXT    NOT NULL,
        due_at     TEXT
    )
    ```
*   **Datetime Serialization:**
    *   `created_at` and `due_at` must be stored as text formatted as `%Y-%m-%dT%H:%M:%S.%f+00:00`, always with six fractional digits and a `+00:00` suffix.
    *   Values read back from the database must be parsed with `datetime.fromisoformat`.
    *   `done` is stored as `0` or `1`.
*   **Class Interface `TaskStore(path: str | Path)`:**
    *   Must act as an asynchronous context manager.
    *   `__aenter__`: Opens one `aiosqlite` connection to `str(path)`, sets `row_factory = aiosqlite.Row`, executes the schema, commits, and returns `self`.
    *   `__aexit__`: Closes the connection and clears it on every exit path (both normal exit and exit via exception).
    *   `db` (property): Returns the open `aiosqlite` connection. When the store is not open (prior to `__aenter__` or after `__aexit__`), raises exactly:
        `RuntimeError("TaskStore is not open; use 'async with'")`
*   **Methods (all asynchronous; each write commits before returning):**
    *   `add(title: str, due_at: datetime | None = None) -> Task`:
        *   Validates `title` and `due_at` by instantiating a `Task` before executing any SQL, ensuring `pydantic.ValidationError` propagates and no database row is written on invalid input.
        *   Sets `created_at` to the current UTC time.
        *   Inserts the row with `done = 0`.
        *   Returns the task read back from the database.
    *   `get(task_id: int) -> Task | None`:
        *   Fetches the task matching `task_id`, or returns `None` if no matching row exists.
    *   `list(overdue: bool = False, now: datetime | None = None) -> list[Task]`:
        *   When `overdue=False`: Returns every task ordered by `id` ascending.
        *   When `overdue=True`: Returns only tasks with `done = 0`, a non-null `due_at`, and `due_at` earlier than `now` (defaulting to current UTC time), ordered by `due_at` ascending and then `id` ascending.
        *   The overdue comparison must be performed in SQL directly on the stored formatted text.
    *   `mark_done(task_id: int) -> Task | None`:
        *   Updates `done = 1` for the specified `task_id` and returns the updated `Task`.
        *   Returns `None` if no task matches `task_id`.
        *   Marking an already-completed task done again returns it, still done.
    *   `remove(task_id: int) -> bool`:
        *   Deletes the task matching `task_id`.
        *   Returns `True` if a row was deleted, `False` if no row had that id.
*   **Id Allocation:**
    *   Ids must be assigned by SQLite `AUTOINCREMENT` and never reused after deletion.
*   **Binary Prohibitions:**
    *   No row may be written to the database for an invalid task.
    *   No stored datetime may use any format other than `%Y-%m-%dT%H:%M:%S.%f+00:00` (six fractional digits must never be dropped).
    *   The store must not be usable after it closes; `.db` must raise `RuntimeError` immediately upon exit.

---

### Specification: Test Suite and Isolation
**Target File(s):** `tests/test_models.py`, `tests/test_storage.py`

*   **Requirements:**
    *   Databases in tests must only be opened as `":memory:"` or as a file under pytest's `tmp_path`. Running the tests must leave no `todo.db` in the repository root.
    *   Tests depending on the local time zone must fix the zone using a fixture with this exact structure:
        ```python
        @pytest.fixture
        def fixed_zone(monkeypatch):
            monkeypatch.setenv("TZ", "Etc/GMT-2")
            time.tzset()
            yield
            monkeypatch.undo()
            time.tzset()
        ```
        The fixture must clear the override and run `time.tzset()` during teardown so no subsequent tests run in the modified zone.

---

**Acceptance Criteria:**

The milestone delivery must pass all sixteen REQUIRED tests specified in Contract §7.1 #1–#16:

1.  In the fixed zone, `ensure_utc` returns an aware datetime with `utcoffset() == timedelta(0)`: for an aware input at `+02:00`, the same instant; for the naive `2030-01-01T12:00`, exactly `2030-01-01T10:00Z`. A `Task` constructed directly with `created_at` and `due_at` both given at `+02:00` holds each as the same instant with `utcoffset() == timedelta(0)`.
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
16. `TaskStore(path).db` raises `RuntimeError("TaskStore is not open; use 'async with'")`, compared by type and message, on a store that was never opened, after its `async with` block exits normally, and after its `async with` block exits by an exception raised inside it.

---

**Verification:**
*   **Goal:** Verify package initialization, model validation, and asynchronous SQLite storage behavior against the full set of M1 test cases.
*   **Success Criteria:**
    *   `tests/test_models.py` executes and passes all model property assertions (Contract §7.1 #1–#4).
    *   `tests/test_storage.py` executes and passes all persistence and query assertions (Contract §7.1 #5–#16).
    *   All 16 tests pass green with zero failures, zero regressions, and leaving no residual database files in the working directory.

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
