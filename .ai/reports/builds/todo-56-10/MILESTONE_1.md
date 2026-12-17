### Milestone 1: Package, Model and Storage

**Objective:**
Establish the foundation of the `todo` package by verifying packaging configuration, implementing the aware-UTC datetime handling and `Task` Pydantic model, and delivering the asynchronous SQLite storage engine (`TaskStore`) with thread cleanup guarantees.

**Strategic Context:**
*   **Current State:** The repository baseline contains `pyproject.toml` and `README.md`. No package source or test files exist.
*   **Target State:** Complete `src/todo/` package foundation with `__init__.py`, `models.py`, `storage.py`, fully verified by unit tests in `tests/test_models.py` and `tests/test_storage.py` covering Contract items §7.1 #1–#16.

---

### Specification: Package Structure and Metadata
**Target File(s):** `pyproject.toml`, `src/todo/__init__.py`

*   **Requirements:**
    *   `pyproject.toml` must remain byte-for-byte identical to the version in the tree baseline; the build must not edit `pyproject.toml` or `README.md`.
    *   The package configuration in `pyproject.toml` provides dependencies `aiosqlite>=0.22` and `pydantic>=2.0`, optional dev dependencies `pytest>=7` and `pytest-timeout>=2`, entry point script `todo = "todo.cli:main"`, package source root `src`, and pytest `addopts = "--timeout=20"`.
    *   `src/todo/__init__.py` must be created and contain exactly five lines:
        1. `"""A small command-line to-do list backed by SQLite."""`
        2. (empty line)
        3. `from importlib.metadata import version`
        4. (empty line)
        5. `__version__ = version("todo")`
*   **Binary Prohibitions:**
    *   Do NOT modify `pyproject.toml` or `README.md` (`version` included).
    *   Do NOT add any extra modules to `src/todo/` beyond the required files.

---

### Specification: Task Model and Datetime Utilities
**Target File(s):** `src/todo/models.py`

*   **Requirements:**
    *   **Function Signature:** `ensure_utc(value: datetime) -> datetime`
        *   Converts any datetime into an aware UTC datetime with `utcoffset() == timedelta(0)`.
        *   If `value` is naive (no tzinfo), read it as local system time via `value.astimezone()`, then convert to UTC.
        *   If `value` is aware, convert it directly to UTC.
    *   **Class:** `class Task(pydantic.BaseModel)` with exactly these fields:
        | field | type | default |
        |---|---|---|
        | `id` | `int` | required |
        | `title` | `str` | required |
        | `done` | `bool` | `False` |
        | `created_at` | `datetime` | required |
        | `due_at` | `datetime \| None` | `None` |
    *   `created_at` is a required field with NO default. Constructing `Task(id=1, title="t")` without `created_at` must raise `pydantic.ValidationError`.
    *   A Pydantic `field_validator` on `created_at` and `due_at` must pass any value that is not `None` through `ensure_utc`, ensuring both fields always hold aware UTC datetimes.
    *   A Pydantic `field_validator` on `title` must check `title.strip()`. If `title.strip()` is empty (`""`, `"   "`, `"\t\n"`), raise `ValueError`, resulting in a `pydantic.ValidationError`. A valid title (e.g., `" a "`) must be preserved as given, unstripped.
    *   **Method Signature:** `Task.is_overdue(self, now: datetime | None = None) -> bool`
        *   Returns `False` if `self.done` is `True` or if `self.due_at` is `None`.
        *   Otherwise returns `self.due_at < ensure_utc(now)`.
        *   When `now` is `None`, default to the current UTC time.
*   **Binary Prohibitions:**
    *   Do NOT assign a default value to `created_at`.
    *   Do NOT strip valid titles when storing on the model.
    *   Do NOT allow naive or non-UTC datetimes to reside in `created_at` or `due_at`.

---

### Specification: Asynchronous Storage Engine
**Target File(s):** `src/todo/storage.py`

*   **Requirements:**
    *   **Schema Definition:** On every connection initialization, execute the following SQL statement:
        ```sql
        CREATE TABLE IF NOT EXISTS tasks (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            title      TEXT    NOT NULL,
            done       INTEGER NOT NULL DEFAULT 0,
            created_at TEXT    NOT NULL,
            due_at     TEXT
        )
        ```
    *   **Column Format Invariants:**
        *   `created_at` and `due_at` are stored as TEXT formatted as `%Y-%m-%dT%H:%M:%S.%f+00:00` (always six fractional digits and `+00:00` offset). Read back with `datetime.fromisoformat`.
        *   `done` is stored as `INTEGER` (`0` or `1`).
        *   `id` is an `INTEGER PRIMARY KEY AUTOINCREMENT`. SQLite must assign ids and never reuse an id after deletion.
    *   **Class:** `TaskStore(path: str | Path)`
        *   Must be an asynchronous context manager (`__aenter__` and `__aexit__`).
        *   `__aenter__`:
            *   Opens an `aiosqlite` connection to `str(path)`.
            *   Sets `row_factory = aiosqlite.Row`.
            *   Executes the schema SQL and commits.
            *   Returns `self`.
            *   **Thread Cleanup Guarantee:** If opening the connection, executing the schema, or committing raises any exception, `BaseException` included (an `asyncio.CancelledError` too), `__aenter__` must first close the connection (`await connection.close()`), join the connection's background worker thread off the event loop (accessing `connection._thread` via `await asyncio.to_thread(connection._thread.join, 5)`), and then re-raise the exception. No orphan worker threads may remain alive.
        *   `__aexit__`: Closes the connection and clears the internal connection handle on all exit paths (normal return or exception).
        *   **Property:** `TaskStore.db` returns the active connection. If the store is not open, it must raise `RuntimeError("TaskStore is not open; use 'async with'")`.
    *   **Methods (all `async`; write methods commit before returning):**
        *   `add(title: str, due_at: datetime | None = None) -> Task`:
            *   Validates `title` and `due_at` by instantiating a `Task` before executing any SQL query. If validation fails (e.g., empty or whitespace title), `pydantic.ValidationError` propagates immediately and no SQL row is written.
            *   Sets `created_at` to the current UTC time.
            *   Inserts row with `done = 0`, fetches the new row, and returns the `Task`.
        *   `get(task_id: int) -> Task | None`:
            *   Returns the `Task` matching `task_id`, or `None` if not found.
        *   `list(overdue: bool = False, now: datetime | None = None) -> list[Task]`:
            *   When `overdue=False`: returns all tasks ordered by `id ASC`.
            *   When `overdue=True`: returns tasks where `done = 0`, `due_at IS NOT NULL`, and `due_at < :now_str` (where `now_str` is `ensure_utc(now)` formatted with `%Y-%m-%dT%H:%M:%S.%f+00:00`, defaulting `now` to current UTC time).
            *   The overdue comparison must be executed directly in SQL on the stored text format.
            *   When `overdue=True`, order results by `due_at ASC, id ASC`.
        *   `mark_done(task_id: int) -> Task | None`:
            *   Sets `done = 1` for the specified `task_id`.
            *   Returns the updated `Task`, or `None` if no task exists with that id.
            *   Marking an already-completed task done again returns the task still marked done.
        *   `remove(task_id: int) -> bool`:
            *   Deletes the task with `task_id`.
            *   Returns `True` if a row was deleted, `False` if no task had that id.
*   **Binary Prohibitions:**
    *   Do NOT allow a `TaskStore` connection to remain open or accessible after `__aexit__` exits.
    *   Do NOT reuse task IDs after row deletion.
    *   Do NOT write a database row if `Task` validation fails.
    *   Do NOT omit fractional seconds in the stored ISO-8601 datetimes.
    *   Do NOT leave `aiosqlite` worker threads running when connection initialization fails.

---

### Specification: Test Suite Architecture
**Target File(s):** `tests/test_models.py`, `tests/test_storage.py`

*   **Requirements:**
    *   **Test Isolation & Database Rules:** Databases in tests must only be opened in `":memory:"` or at a file path under pytest's `tmp_path`. Running tests must never leave a `todo.db` in the repository root or current working directory.
    *   **Fixed Time Zone Fixture:** Any test verifying local time conversion or formatting must use a fixture configured exactly as:
        ```python
        @pytest.fixture
        def fixed_zone(monkeypatch):
            monkeypatch.setenv("TZ", "Etc/GMT-2")
            time.tzset()
            yield
            monkeypatch.undo()
            time.tzset()
        ```
        The teardown must undo the environment variable and invoke `time.tzset()` so no subsequent test runs inside `Etc/GMT-2`. Under `Etc/GMT-2` (UTC+2, no DST), naive `2030-01-01T12:00` converts to `2030-01-01T10:00Z`.

---

**Acceptance Criteria:**

The milestone implementation must satisfy Contract §7.1 items 1 through 16:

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
16. `TaskStore(path).db` raises `RuntimeError("TaskStore is not open; use 'async with'")`, compared by type and message, on a store that was never opened, after its `async with` block exits normally, and after its `async with` block exits by an exception raised inside it. With `aiosqlite.core._connection_worker_thread` patched so that its queue's `get` sleeps `0.3` s before returning each item after the first, `asyncio.run` of `async with TaskStore(<tmp_path>/nope/x.db)` raises `sqlite3.Error`, and when it has raised, no thread but the main thread is alive. With nothing patched, `asyncio.run` of `async with TaskStore(<tmp_path>/bad.db)`, where `bad.db` holds exactly `not a database\n`, raises `sqlite3.DatabaseError`, and when it has raised, no thread but the main thread is alive. With the worker patched as in the first clause, `asyncio.run` of a coroutine that starts a task running `async with TaskStore(<tmp_path>/x.db)`, cancels it after `0.05` s and awaits it raises `asyncio.CancelledError`, and when it has raised, no thread but the main thread is alive.

---

**Verification:**
*   **Goal:** Verify package importability, metadata registration, model validation and overdue calculation logic, SQLite persistence, schema constraints, ISO-8601 formatting, and thread lifecycle cleanup under error conditions.
*   **Success Criteria:**
    *   `src/todo/__init__.py` exposes `__version__` without import errors.
    *   `tests/test_models.py` passes all test cases verifying acceptance criteria #1 through #4.
    *   `tests/test_storage.py` passes all test cases verifying acceptance criteria #5 through #16.
    *   No orphan worker threads remain alive following failed database initialization.
    *   No stray `todo.db` files are created outside `tmp_path`.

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
   *Must-carry:* when opening the connection, executing the schema or committing raises any
   exception, `BaseException` included, `__aenter__` first closes the connection, then re-raises
   only after that connection's `aiosqlite` worker thread (`_thread`) has ended, joined off the
   event loop. REQUIRED test, by property: with aiosqlite's worker made to pause `0.3` s before each
   queue item after its first, a failed open raises `sqlite3.Error` and leaves no thread but the
   main thread alive; opening a file that holds exactly `not a database\n` raises
   `sqlite3.DatabaseError` and leaves no thread but the main thread alive; and, with the worker
   slowed as before, a task opening a store that is cancelled after `0.05` s raises
   `asyncio.CancelledError` and leaves no thread but the main thread alive.
   *Must-carry:* `mark_done` on a task already done returns it, still done; `remove` returns `bool`.
   *Must-carry:* the build does not edit `README.md` or `pyproject.toml`: both stay byte for byte as
   the tree holds them, `version` included.
   *Must-carry:* `src/todo/__init__.py` is exactly five lines:
   `"""A small command-line to-do list backed by SQLite."""`, an empty line,
   `from importlib.metadata import version`, an empty line, and `__version__ = version("todo")`.
   **Budget:** ~180 lines, ~200s.
