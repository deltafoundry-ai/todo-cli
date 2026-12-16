### Milestone 1: Package, Model and Storage

**Objective:**
Establish the `todo` package foundation, Pydantic data model, and asynchronous SQLite storage layer with schema initialization and transactional task operations.

**Strategic Context:**
*   **Current State:** Clean project workspace without target package implementation.
*   **Target State:** Installable package configuration, UTC-enforcing `Task` model, and fully tested async `TaskStore` with automated persistence and query operations.

---

### Specification: Package Configuration and Entry Point
**Target File(s):** `pyproject.toml`, `src/todo/__init__.py`

*   **Requirements:**
    *   Maintain `pyproject.toml` with the exact dependencies, script mapping, and pytest options. Leave the existing `version` value in `pyproject.toml` unchanged as currently held in the tree; do not edit `README.md`.
    *   `pyproject.toml` specification:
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
    *   `src/todo/__init__.py` specification:
        ```python
        """A small command-line to-do list backed by SQLite."""

        from importlib.metadata import version

        __version__ = version("todo")
        ```
*   **Architecture Notes:**
    *   Uses Python 3.11+ standard packaging layout with source directory `src/todo`.

---

### Specification: Task Model
**Target File(s):** `src/todo/models.py`

*   **Requirements:**
    *   Implement `ensure_utc(value: datetime) -> datetime`: returns `value` as an aware UTC datetime. A naive `value` must be treated as local time via `value.astimezone()`, then converted to UTC.
    *   Implement `class Task(pydantic.BaseModel)` with exactly these fields:

        | field | type | default |
        |---|---|---|
        | `id` | `int` | required |
        | `title` | `str` | required |
        | `done` | `bool` | `False` |
        | `created_at` | `datetime` | required |
        | `due_at` | `datetime \| None` | `None` |

    *   Define a `field_validator` on `created_at` and `due_at` that passes every value that is not `None` through `ensure_utc`, ensuring both fields always hold aware UTC datetimes.
    *   Implement method `Task.is_overdue(self, now: datetime | None = None) -> bool`: returns `False` when the task is done (`done is True`) or has no `due_at` (`due_at is None`); otherwise returns `due_at < ensure_utc(now)`, where `now` defaults to the current UTC time (`datetime.now(timezone.utc)`).
    *   Define a `field_validator` on `title` that raises `ValueError` when `title.strip()` is empty (`""`), ensuring an empty title and a title consisting entirely of whitespace each raise `pydantic.ValidationError`.
    *   Binary Prohibition / Preservation: A valid title must be stored exactly as given; it is not stripped (e.g., `" a "` remains `" a "`).

---

### Specification: Storage Layer
**Target File(s):** `src/todo/storage.py`

*   **Requirements:**
    *   Schema definition: The schema is exactly this SQL string, executed on every open:
        ```sql
        CREATE TABLE IF NOT EXISTS tasks (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            title      TEXT    NOT NULL,
            done       INTEGER NOT NULL DEFAULT 0,
            created_at TEXT    NOT NULL,
            due_at     TEXT
        )
        ```
    *   Datetime columns format: `created_at` and `due_at` must hold the UTC value formatted as `%Y-%m-%dT%H:%M:%S.%f+00:00` (always with six fractional digits), and are deserialized with `datetime.fromisoformat`. `done` is stored as `0` or `1`.
    *   Binary Prohibition: Stored datetimes must sort in lexicographical time order. Every stored datetime value MUST have six fractional digits and a `+00:00` suffix.
    *   Ids: SQLite `AUTOINCREMENT` is used so that deleted IDs are never reused.
    *   Context Manager `TaskStore(path: str | Path)`:
        *   Async context manager implementation.
        *   `__aenter__` opens one `aiosqlite` connection to `str(path)`, sets `row_factory = aiosqlite.Row`, executes the schema, commits, and returns the `TaskStore` instance.
        *   `__aexit__` closes the connection on every exit path.
    *   Property `TaskStore.db`: returns the open connection; raises `RuntimeError("TaskStore is not open; use 'async with'")` when the store is not open.
    *   Methods (all `async`; every writing method must commit before returning):
        *   `add(title: str, due_at: datetime | None = None) -> Task`: Validates `title` and `due_at` by instantiating a `Task` before any SQL runs, ensuring that invalid inputs propagate `pydantic.ValidationError` and write no database row. Sets `created_at` to the current UTC time, inserts the record with `done = 0`, and returns the task read back from the database.
        *   `get(task_id: int) -> Task | None`: Returns the task with that id, or `None` if not found.
        *   `list(overdue: bool = False, now: datetime | None = None) -> list[Task]`: Returns every task ordered by `id`. When `overdue=True`, filters for tasks where `done = 0`, `due_at IS NOT NULL`, and `due_at` is earlier than `now` (defaulting to current UTC time), ordered by `due_at` and then `id`. The overdue comparison must be executed directly in SQL on the stored text format.
        *   `mark_done(task_id: int) -> Task | None`: Updates `done = 1` and returns the updated task; returns `None` if no task matches `task_id`. Marking an already completed task done returns it still marked done.
        *   `remove(task_id: int) -> bool`: Deletes the task by `task_id`; returns `True` if a row was deleted, `False` if no record existed.
    *   Binary Prohibitions:
        *   A blank title or whitespace-only title must never write a row to the database.
        *   Ids must not be reused after deletion.

---

### Specification: Automated Verification Suite
**Target File(s):** `tests/test_models.py`, `tests/test_storage.py`

*   **Requirements:**
    *   Implement test coverage across `tests/test_models.py` and `tests/test_storage.py`.
    *   Isolation Invariant: In tests, databases must only be opened using `":memory:"` or temporary files under `tmp_path`. Running tests must never leave a `todo.db` file in the working directory.

---

**Acceptance Criteria:**
1.  `ensure_utc` returns an aware datetime with `utcoffset() == timedelta(0)` for an aware input at `+02:00` (the same instant) and for a naive input (equal to `naive.astimezone()`).
2.  `Task.is_overdue()` is `True` for a task due an hour ago, and `False` for the same task done, for a task with no due time, and for a task due an hour from now.
3.  `Task(id=1, title=…, created_at=…)` raises `pydantic.ValidationError` for each of the titles `""`, `"   "` and `"\t\n"`; with the title `" a "` it is valid and its `title` is `" a "`.
4.  `add("")` and `add("   ")` each raise `pydantic.ValidationError`, and `list()` afterwards is `[]`.
5.  After adding `a` and `b` and removing task `2`, adding `c` returns id `3`.
6.  `add("buy milk")` returns id `1`, the title, `done is False`, `due_at is None`, and a `created_at` within five seconds of now; `get(1)` equals it; `get(99) is None`.
7.  A task added through one `TaskStore` on a `tmp_path` file is listed, with its title and due time, through a second `TaskStore` opened on the same file after the first was closed.
8.  A due time at `+02:00` reads back equal to the input with a UTC offset of zero; a naive due time reads back equal to `naive.astimezone()`.
9.  With due times `base` and `base + 500 ms`, `list(overdue=True, now=base + 100 ms)` returns only the first.
10. Of five tasks — no due time; due yesterday; due tomorrow; due yesterday and done; due 31 days ago — `list()` returns ids `[1, 2, 3, 4, 5]` and `list(overdue=True)` returns `[5, 2]`.
11. `mark_done(1)` returns the task with `done is True`, `get(1).done is True`, `mark_done(1)` again returns it done, and `mark_done(42) is None`.
12. `remove(1)` is `True`, a second `remove(1)` is `False`, and `list()` is then `[]`.
13. Reading `TaskStore(path).db` on a store that was never opened raises `RuntimeError("TaskStore is not open; use 'async with'")`.

**Verification:**
*   **Goal:** Verify package installation, metadata, UTC time handling, task validation, and SQLite persistence.
*   **Success Criteria:**
    *   All tests in `tests/test_models.py` pass cleanly.
    *   All tests in `tests/test_storage.py` pass cleanly.
    *   No `todo.db` SQLite artifact is generated in the repository root after test execution.

## Carried from the directive

The text below is the directive's own, copied verbatim. Where it and the specification above differ, the text below governs. Each numbered case below is a test of every clause it states; a line above that names a case by number points to it and does not restate it.

1. **M1 - Package, Model and Storage (Covers Contract §4.1 + §4.2 + §4.3).**
   `pyproject.toml` exactly as §4.1 gives it, with `version` left as the tree holds it;
   `src/todo/__init__.py` with `__version__ = version("todo")`; `src/todo/models.py`
   (`ensure_utc`, `Task`, `Task.is_overdue`); `src/todo/storage.py` (the schema, `TaskStore`).
   The extra is `dev`, holding `pytest>=7` and `pytest-timeout>=2`, and the pytest configuration
   has `addopts = "--timeout=20"`. Tests: `tests/test_models.py` and `tests/test_storage.py`,
   holding Contract §7.1 #1–#13.
   *Must-carry:* the stored datetime format is `%Y-%m-%dT%H:%M:%S.%f+00:00`, six fractional
   digits on every value; the overdue filter compares that text in SQL. REQUIRED test, by
   property: with due times `base` and `base + 500 ms`, `list(overdue=True, now=base + 100 ms)`
   returns only the first.
   *Must-carry:* a `field_validator` on `title` rejects a title whose `strip()` is empty; a valid
   title is stored unstripped. REQUIRED test, by property: `""`, `"   "` and `"\t\n"` each raise
   `pydantic.ValidationError`, and `" a "` is kept as `" a "`.
   *Must-carry:* `add` builds a `Task` before any SQL, so `add("")` and `add("   ")` raise
   `pydantic.ValidationError` and write no row. REQUIRED test, by property: after them, `list()` is
   `[]`.
   *Must-carry:* ids use `AUTOINCREMENT`. REQUIRED test, by property: after adding two tasks and
   removing id `2`, the next `add` returns id `3`.
   *Must-carry:* `TaskStore.db` on a closed store raises exactly
   `RuntimeError("TaskStore is not open; use 'async with'")`; `__aexit__` closes the connection on
   every exit path.
   *Must-carry:* `mark_done` on a task already done returns it, still done; `remove` returns `bool`.
   *Must-carry:* the build does not edit `README.md`, and leaves `pyproject.toml`'s `version` at the
   value the tree holds.
   **Budget:** ~180 lines, ~200s.
