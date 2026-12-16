### Milestone 1: Package, Model and Storage

**Objective:**
Establish the project packaging configuration and core foundation for the `todo` package, implementing the aware UTC datetime conversion utilities, the `Task` Pydantic model with strict validation rules, and the asynchronous `TaskStore` SQLite persistence layer.

**Strategic Context:**
*   **Current State:** Baseline repository initialized from template.
*   **Target State:** Complete data model, asynchronous persistence layer, package configuration, and automated test suites for models and storage satisfying Contract §4.1, §4.2, §4.3, and automated verification items #1–#16 of §7.1.

---

### Specification: Package Configuration
**Target File(s):** `pyproject.toml`, `src/todo/__init__.py`

*   **Requirements:**
    *   Maintain `pyproject.toml` with the exact configuration specified in Contract §4.1:
        ```toml
        [build-system]
        requires = ["setuptools>=61"]
        build-backend = "setuptools.build_meta"

        [project]
        name = "todo"
        version = "0.1.0"
        description = "A small command-line to-do list backed by SQLite"
        readme = "README.md"
        requires-python = ">=3.11"
        dependencies = [
            "aiosqlite>=0.19",
            "pydantic>=2.0",
        ]

        [project.optional-dependencies]
        dev = [
            "pytest>=7",
            "pytest-timeout>=2",
        ]

        [project.scripts]
        todo = "todo.cli:main"

        [tool.setuptools.packages.find]
        where = ["src"]

        [tool.pytest.ini_options]
        testpaths = ["tests"]
        addopts = "--timeout=20"
        ```
    *   **Binary Prohibition & Preservation:** The build does not edit `README.md`, and leaves `pyproject.toml`'s `version` at whatever value the tree already holds.
    *   `src/todo/__init__.py` must contain exactly:
        ```python
        """A small command-line to-do list backed by SQLite."""

        from importlib.metadata import version

        __version__ = version("todo")
        ```
    *   The package directory `src/todo/` must not contain any auxiliary modules beyond the five defined in Contract §2.

---

### Specification: Task Model & Datetime Handling
**Target File(s):** `src/todo/models.py`

*   **Requirements:**
    *   `ensure_utc(value: datetime) -> datetime`:
        *   Converts `value` to an aware UTC datetime (`utcoffset() == timedelta(0)`).
        *   If `value` is naive, it must be treated as local time by calling `value.astimezone()`, and then converted to UTC.
        *   If `value` is already timezone-aware, convert to UTC representing the same instant.
    *   `class Task(pydantic.BaseModel)`:
        *   Defined with exactly the following fields:

            | field | type | default |
            |---|---|---|
            | `id` | `int` | required |
            | `title` | `str` | required |
            | `done` | `bool` | `False` |
            | `created_at` | `datetime` | required |
            | `due_at` | `datetime \| None` | `None` |

        *   `created_at` is a required field with no default. Omitting `created_at` must raise `pydantic.ValidationError`.
        *   One `field_validator` on `created_at` and `due_at` passes every value that is not `None` through `ensure_utc`, guaranteeing both fields always store aware UTC datetimes.
        *   A `field_validator` on `title`:
            *   Raises `ValueError` when `title.strip()` is empty (rejecting `""`, `"   "`, `"\t\n"` with `pydantic.ValidationError`).
            *   **Binary Prohibition:** A valid title must be stored as given and MUST NOT be stripped (e.g. `" a "` is preserved as `" a "`).
    *   `Task.is_overdue(self, now: datetime | None = None) -> bool`:
        *   Returns `False` if `self.done` is `True` or if `self.due_at` is `None`.
        *   Otherwise returns `self.due_at < ensure_utc(now)`, where `now` defaults to the current UTC time (`datetime.now(timezone.utc)`).

---

### Specification: SQLite Asynchronous Storage Layer
**Target File(s):** `src/todo/storage.py`

*   **Requirements:**
    *   **Database Schema:**
        Executed on every database open:
        ```sql
        CREATE TABLE IF NOT EXISTS tasks (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            title      TEXT    NOT NULL,
            done       INTEGER NOT NULL DEFAULT 0,
            created_at TEXT    NOT NULL,
            due_at     TEXT
        )
        ```
    *   **Primary Keys:**
        *   Ids are assigned by SQLite (`AUTOINCREMENT`) and must never be reused after a delete.
    *   **Datetime Serialization:**
        *   `created_at` and `due_at` MUST be stored formatted as text with `%Y-%m-%dT%H:%M:%S.%f+00:00`, always containing exactly six fractional digits and the `+00:00` offset literal.
        *   **Binary Prohibition:** Stored datetimes in any other form are forbidden; fractional seconds must never be dropped.
        *   Values are read back from SQL using `datetime.fromisoformat`.
        *   `done` is stored as integer `0` or `1`.
    *   `TaskStore(path: str | Path)` async context manager:
        *   `__aenter__` opens an `aiosqlite` connection to `str(path)`, sets `row_factory = aiosqlite.Row`, executes the schema, commits, and returns the store instance (`self`).
        *   `__aexit__` closes the connection and clears it on every exit path (both normal exit and exit via exception).
        *   **Property `TaskStore.db`:** returns the open connection. If the store is not open (prior to `__aenter__` or after `__aexit__`), raises exactly:
            `RuntimeError("TaskStore is not open; use 'async with'")`
    *   **Methods (all `async`, committing changes before returning):**
        *   `add(title: str, due_at: datetime | None = None) -> Task`:
            *   **Binary Prohibition:** Validates `title` and `due_at` by constructing a `Task` before executing any SQL statement. If validation fails (e.g., blank title), `pydantic.ValidationError` propagates and no database row is written.
            *   Sets `created_at` to the current UTC time, inserts the row with `done = 0`, and returns the `Task` read back from the database.
        *   `get(task_id: int) -> Task | None`:
            *   Returns the task with id `task_id`, or `None` if no matching row exists.
        *   `list(overdue: bool = False, now: datetime | None = None) -> list[Task]`:
            *   When `overdue=False`, returns every task ordered by `id ASC`.
            *   When `overdue=True`, returns only tasks where `done = 0`, `due_at IS NOT NULL`, and `due_at` is earlier than `now` (defaulting to current UTC time).
            *   The overdue comparison MUST be evaluated in SQL on the stored text format (`%Y-%m-%dT%H:%M:%S.%f+00:00`).
            *   Ordered by `due_at ASC, id ASC`.
        *   `mark_done(task_id: int) -> Task | None`:
            *   Sets `done = 1` for `task_id` and returns the updated `Task`.
            *   Returns `None` if no task with `task_id` exists.
            *   Marking an already done task done again returns it, still done.
        *   `remove(task_id: int) -> bool`:
            *   Deletes the task with `task_id`.
            *   Returns `True` if a row was deleted; `False` if no task had that id.

---

### Specification: Test Suites for Model and Storage
**Target File(s):** `tests/test_models.py`, `tests/test_storage.py`

*   **Requirements:**
    *   Implement Contract §7.1 test items #1–#4 in `tests/test_models.py`.
    *   Implement Contract §7.1 test items #5–#16 in `tests/test_storage.py`.
    *   **Test Isolation & Rules (Contract §5.2, §5.3):**
        *   A test opens a database only as `":memory:"` or under `tmp_path`. Running tests must leave no `todo.db` in the working directory.
        *   Timezone tests fix the local zone to `Etc/GMT-2` (UTC+2) using `monkeypatch.setenv("TZ", "Etc/GMT-2")` and `time.tzset()`, restoring it on teardown with `time.tzset()`.

---

**Acceptance Criteria:**

1.  In the fixed zone (`Etc/GMT-2`), `ensure_utc` returns an aware datetime with `utcoffset() == timedelta(0)`: for an aware input at `+02:00`, the same instant; for the naive `2030-01-01T12:00`, exactly `2030-01-01T10:00Z`.
2.  `Task.is_overdue()` is `True` for a task due an hour ago, and `False` for the same task done, for a task with no due time, and for a task due an hour from now.
3.  `Task(id=1, title=…, created_at=…)` raises `pydantic.ValidationError` for each of the titles `""`, `"   "` and `"\t\n"`; with the title `" a "` it is valid and its `title` is `" a "`.
4.  `Task(id=1, title="t")`, with no `created_at`, raises `pydantic.ValidationError`.
5.  `add("")` and `add("   ")` each raise `pydantic.ValidationError`, and `list()` afterwards is `[]`.
6.  After adding `a` and `b` and removing task `2`, adding `c` returns id `3`.
7.  `add("buy milk")` returns id `1`, the title, `done is False`, `due_at is None`, and a `created_at` within five seconds of now; `get(1)` equals it; `get(99) is None`.
8.  A task added through one `TaskStore` on a `tmp_path` file is listed, with its title and due time, through a second `TaskStore` opened on the same file after the first was closed.
9.  In the fixed zone, a due time at `+02:00` reads back equal to the input with a UTC offset of zero, and the naive due time `2030-01-01T12:00` reads back as exactly `2030-01-01T10:00Z`.
10. With due times `base` and `base + 500 ms`, `list(overdue=True, now=base + 100 ms)` returns only the first.
11. After adding a task due `2030-01-01T00:00:00Z`, `SELECT due_at, created_at FROM tasks` through `store.db` returns a `due_at` of exactly `2030-01-01T00:00:00.000000+00:00`, and a `created_at` that matches `^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{6}\+00:00$`.
12. Of five tasks — no due time; due yesterday; due tomorrow; due yesterday and done; due 31 days ago — `list()` returns ids `[1, 2, 3, 4, 5]` and `list(overdue=True)` returns `[5, 2]`.
13. With no `now` given, `list(overdue=True)` includes a task due one minute ago and leaves out a task due one hour from now.
14. `mark_done(1)` returns the task with `done is True`, `get(1).done is True`, `mark_done(1)` again returns it done, and `mark_done(42) is None`.
15. `remove(1)` is `True`, a second `remove(1)` is `False`, and `list()` is then `[]`.
16. `TaskStore(path).db` raises `RuntimeError("TaskStore is not open; use 'async with'")`, compared by type and message, on a store that was never opened, after its `async with` block exits normally, and after its `async with` block exits by an exception raised inside it.

---

**Verification:**
*   **Goal:** Verify all unit tests for the data model, datetime conversions, and asynchronous SQLite storage layer pass with full fidelity against Contract §7.1 items #1–#16.
*   **Success Criteria:**
    *   `tests/test_models.py` passes all test cases (verifying acceptance criteria #1–#4).
    *   `tests/test_storage.py` passes all test cases (verifying acceptance criteria #5–#16).
    *   No stray `todo.db` file is created in the working directory during test runs.

## Carried from the directive

The text below is the directive's own, copied verbatim. Where it and the specification above differ, the text below governs. Each numbered case below is a test of every clause it states; a line above that names a case by number points to it and does not restate it.

1. **M1 - Package, Model and Storage (Covers Contract §4.1 + §4.2 + §4.3).**
   `pyproject.toml` exactly as §4.1 gives it, with `version` left as the tree holds it;
   `src/todo/__init__.py` with `__version__ = version("todo")`; `src/todo/models.py`
   (`ensure_utc`, `Task`, `Task.is_overdue`); `src/todo/storage.py` (the schema, `TaskStore`).
   The extra is `dev`, holding `pytest>=7` and `pytest-timeout>=2`, and the pytest configuration
   has `addopts = "--timeout=20"`. Tests: `tests/test_models.py` and `tests/test_storage.py`,
   holding Contract §7.1 #1–#16.
   *Must-carry:* the stored datetime format is `%Y-%m-%dT%H:%M:%S.%f+00:00`, six fractional
   digits on every value, and `now` is compared in the same form; the overdue filter compares
   that text in SQL. REQUIRED tests, by property: a due time of `2030-01-01T00:00:00Z` is stored
   as exactly `2030-01-01T00:00:00.000000+00:00`, read raw through `store.db`; and with due times
   `base` and `base + 500 ms`, `list(overdue=True, now=base + 100 ms)` returns only the first.
   *Must-carry:* tests that depend on the local zone fix it as Contract §5.3 says, in
   `Etc/GMT-2`. REQUIRED test, by property: there, the naive `2030-01-01T12:00` becomes exactly
   `2030-01-01T10:00Z`, through `ensure_utc` and through a stored due time.
   *Must-carry:* `created_at` is a required field with no default. REQUIRED test, by property:
   `Task(id=1, title="t")` raises `pydantic.ValidationError`.
   *Must-carry:* with no `now`, `list(overdue=True)` compares with the current UTC time.
   REQUIRED test, by property: a task due one minute ago is listed, one due in an hour is not.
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
   *Must-carry:* the build does not edit `README.md`, and leaves `pyproject.toml`'s `version` at the
   value the tree holds.
   **Budget:** ~180 lines, ~200s.
