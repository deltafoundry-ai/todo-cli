### Milestone 1: Package, Model and Storage

**Objective:**
Establish the foundation of the `todo` package by defining the package metadata, implementing the UTC-normalized Pydantic `Task` domain model, and building the asynchronous SQLite-backed `TaskStore` persistence layer.

**Strategic Context:**
*   **Current State:** Baseline repository holding `pyproject.toml` and `README.md`.
*   **Target State:** Installable package `todo` with runtime dependencies (`aiosqlite>=0.19`, `pydantic>=2.0`) and development dependencies (`pytest>=7`, `pytest-timeout>=2`), exposing the domain model in `src/todo/models.py`, persistence in `src/todo/storage.py`, and verified via `tests/test_models.py` and `tests/test_storage.py`.

---

### Specification: Package Initialization and Metadata
**Target File(s):** `src/todo/__init__.py`, `pyproject.toml`, `README.md`

*   **Requirements:**
    *   `pyproject.toml` is in the tree before the build; the build leaves `pyproject.toml` byte for byte as it is, `version` included.
    *   The build does not edit `README.md`: it stays byte for byte as the tree holds it.
    *   `src/todo/__init__.py` must be created with exactly five lines:
        Line 1: `"""A small command-line to-do list backed by SQLite."""`
        Line 2: empty line
        Line 3: `from importlib.metadata import version`
        Line 4: empty line
        Line 5: `__version__ = version("todo")`
*   **Architecture Notes:**
    *   No other modules are introduced into `src/todo/` during M1.

---

### Specification: Task Domain Model
**Target File(s):** `src/todo/models.py`

*   **Requirements:**
    *   **Time Normalization Function:**
        *   Signature: `ensure_utc(value: datetime) -> datetime`
        *   Returns `value` as an aware UTC datetime.
        *   A naive `value` is read as local time (`value.astimezone()`), then converted to UTC.
    *   **Task Model Definition:**
        *   `class Task(pydantic.BaseModel)` with exactly these fields:

            | field | type | default |
            |---|---|---|
            | `id` | `int` | required |
            | `title` | `str` | required |
            | `done` | `bool` | `False` |
            | `created_at` | `datetime` | required |
            | `due_at` | `datetime \| None` | `None` |

        *   `created_at` is a required field with no default.
    *   **Field Validators:**
        *   One `field_validator` on `created_at` and `due_at` passes every value that is not `None` through `ensure_utc`, so both fields always hold aware UTC datetimes (`utcoffset() == timedelta(0)`).
        *   A `field_validator` on `title` raises `ValueError` when `title.strip()` is empty, so an empty title (`""`), whitespace-only title (`"   "`), and tab/newline title (`"\t\n"`) each raise `pydantic.ValidationError`.
        *   A valid title is stored as given: it is not stripped (e.g., `" a "` remains `" a "`).
    *   **Overdue Check Method:**
        *   Signature: `Task.is_overdue(self, now: datetime | None = None) -> bool`
        *   Returns `False` when the task is done (`self.done is True`) or has no `due_at` (`self.due_at is None`).
        *   Otherwise returns `due_at < ensure_utc(now)`, where `now` defaults to the current UTC datetime when omitted.
*   **Binary Prohibitions:**
    *   *A blank title:* A title of only whitespace is rejected like an empty one; it must not be accepted.
    *   *Unaware datetimes:* Datetimes stored in `Task` must never be naive; they must be aware UTC.

---

### Specification: Asynchronous Task Storage
**Target File(s):** `src/todo/storage.py`

*   **Requirements:**
    *   **Database Schema:**
        *   Executed on every store open via `aiosqlite`:
            ```sql
            CREATE TABLE IF NOT EXISTS tasks (
                id         INTEGER PRIMARY KEY AUTOINCREMENT,
                title      TEXT    NOT NULL,
                done       INTEGER NOT NULL DEFAULT 0,
                created_at TEXT    NOT NULL,
                due_at     TEXT
            )
            ```
    *   **Column Formatting & Parsing:**
        *   `created_at` and `due_at` hold the UTC value formatted as `%Y-%m-%dT%H:%M:%S.%f+00:00`, always with six fractional digits. A value never drops its fraction.
        *   Read back from SQL with `datetime.fromisoformat`.
        *   `done` column holds `0` or `1`.
    *   **Context Management (`TaskStore`):**
        *   `TaskStore(path: str | Path)` is an async context manager.
        *   `__aenter__` opens one `aiosqlite` connection to `str(path)`, sets `row_factory = aiosqlite.Row`, executes the schema, commits, and returns `self`.
        *   `__aexit__` closes the connection and clears it on every exit path (both normal exit and exit via exception).
    *   **Connection Property:**
        *   `TaskStore.db` property returns the open `aiosqlite.Connection`.
        *   Raises `RuntimeError("TaskStore is not open; use 'async with'")` when the store is not open (never opened, or after `__aexit__`).
    *   **Methods (all `async`; each that writes commits before returning):**

        | method | behaviour |
        |---|---|
        | `add(title: str, due_at: datetime \| None = None) -> Task` | Validates `title` and `due_at` by building a `Task` before any SQL runs, so a `pydantic.ValidationError` propagates and no row is written. Sets `created_at` to the current UTC time, inserts the row with `done = 0`, and returns the task read back from the database. |
        | `get(task_id: int) -> Task \| None` | The task with that id, or `None`. |
        | `list(overdue: bool = False, now: datetime \| None = None) -> list[Task]` | Every task, ordered by `id`. With `overdue=True`, only the tasks with `done = 0`, a `due_at`, and `due_at` earlier than `now` (default: the current UTC time), ordered by `due_at` and then `id`; the comparison is made in SQL on the stored text. |
        | `mark_done(task_id: int) -> Task \| None` | Sets `done = 1` and returns the updated task; returns `None` when no task has that id. Marking a done task done again returns it, still done. |
        | `remove(task_id: int) -> bool` | Deletes the task; `True` if a row was deleted, `False` if none had that id. |

    *   **Key Invariants:**
        *   `now` in `list(overdue=True, now=...)` is formatted as `%Y-%m-%dT%H:%M:%S.%f+00:00` for comparison against stored SQL text. A `now` provided with an offset (e.g. `+02:00`) compares as its UTC instant.
        *   Overdue tasks due at the exact same instant are ordered by `id`.
        *   Task IDs are generated via SQLite `AUTOINCREMENT` and are never reused after deletion.
*   **Binary Prohibitions:**
    *   *A row written for an invalid task:* `add` must validate inputs before any SQL runs; no partial or rolled-back row should be generated for invalid data.
    *   *A reused id:* IDs must strictly follow `AUTOINCREMENT`.
    *   *Stored datetimes in another form:* Every stored value must adhere to `%Y-%m-%dT%H:%M:%S.%f+00:00` with six fractional digits and `+00:00` suffix.
    *   *A store usable after it closes:* `.db` must raise `RuntimeError("TaskStore is not open; use 'async with'")` once `async with` exits by any path.

---

### Specification: Test Suite Infrastructure
**Target File(s):** `tests/test_models.py`, `tests/test_storage.py`

*   **Requirements:**
    *   **Timezone Fixture:**
        *   Any test depending on the local time zone must fix it with a fixture of this exact form:
            ```python
            @pytest.fixture
            def fixed_zone(monkeypatch):
                monkeypatch.setenv("TZ", "Etc/GMT-2")
                time.tzset()
                yield
                monkeypatch.undo()
                time.tzset()
            ```
        *   Teardown removes the override first and calls `time.tzset()` after it, ensuring no later test runs in the fixed zone.
        *   Fixed zone is `Etc/GMT-2` (UTC+2, no daylight saving): naive `2030-01-01T12:00` becomes `2030-01-01T10:00Z`.
    *   **Database Isolation in Tests:**
        *   A test opens a database only as `":memory:"` or as a file under `tmp_path`.
        *   Running the test suite leaves no `todo.db` in the repository or current working directory.

---

**Acceptance Criteria:**
(Authoritative items 1–16 from Contract §7.1):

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
*   **Goal:** Verify package initialization, Pydantic model validation and overdue calculations, and asynchronous SQLite storage functionality including transactions, datetime formatting, and connection lifecycle.
*   **Success Criteria:**
    *   `tests/test_models.py` passes, verifying items 1–4.
    *   `tests/test_storage.py` passes, verifying items 5–16.
    *   Zero side-effect files (such as `todo.db`) are created in the working tree outside `tmp_path`.
    *   `pyproject.toml` and `README.md` remain unmodified from the repository baseline.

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
