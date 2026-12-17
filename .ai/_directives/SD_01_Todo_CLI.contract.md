# Strategic Directive: Todo CLI (SD-01) — Contract

> **Contract file for `SD_01_Todo_CLI.md`.** It holds the directive's prescriptions: the files,
> their signatures and literals, the proscriptions and the acceptance criteria. The planner
> locates it from the front door's filename stem and slices it by section for each milestone.

---

## 1. Project Goal

Build `todo`, a command-line to-do list: an installable Python package whose `todo` command adds,
lists, completes and removes tasks kept in a SQLite file. Storage is asynchronous (`asyncio` and
`aiosqlite`); a task is a Pydantic model.

---

## 2. Target Scope

*   **Language:** Python 3.11 or newer.
*   **Package:** `todo`, in the `src/` layout.

**Files the build writes:**

*   `pyproject.toml` — the package, its dependencies, its `dev` extra, its entry point and the
    pytest configuration (§4.1). The tree already holds it, and the build leaves it byte for byte
    as it is, `version` included.
*   `src/todo/__init__.py` — the package docstring and `__version__` (§4.1)
*   `src/todo/models.py` — `ensure_utc` and the `Task` model (§4.2)
*   `src/todo/storage.py` — the schema and the async `TaskStore` (§4.3)
*   `src/todo/cli.py` — argument parsing, the list table, the commands and `main` (§4.4)
*   `src/todo/__main__.py` — `python -m todo` (§4.5)

**Test files the build writes:**

*   `tests/test_models.py`
*   `tests/test_storage.py`
*   `tests/test_cli.py`

The package has no other modules.

---

## 3. Implementation Strategy

Two milestones. M1 builds the package, the task model and the storage layer; M2 builds the
command-line interface and the entry points on top of them. Each module's tests are in the test
file named for it in §2.

---

## 4. Bounding Box Constraints

### 4.1 Package (`pyproject.toml`, `src/todo/__init__.py`)

`pyproject.toml` is in the tree before the build, and the build leaves it byte for byte as it is.
It is exactly this, where `…` stands for the version the tree holds:

```toml
[build-system]
requires = ["setuptools>=61"]
build-backend = "setuptools.build_meta"

[project]
name = "todo"
version = "…"
description = "A small command-line to-do list backed by SQLite"
readme = "README.md"
requires-python = ">=3.11"
dependencies = [
    "aiosqlite>=0.22",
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

`src/todo/__init__.py` is exactly this, `__version__ = version("todo")`: `@produces: SD-01/package.version`

```python
"""A small command-line to-do list backed by SQLite."""

from importlib.metadata import version

__version__ = version("todo")
```

### 4.2 Task Model (`models.py`)

*   `ensure_utc(value: datetime) -> datetime` returns `value` as an aware UTC datetime. A naive
    `value` is read as local time (`value.astimezone()`), then converted to UTC.
*   `class Task(pydantic.BaseModel)`, with exactly these fields:

    | field | type | default |
    |---|---|---|
    | `id` | `int` | required |
    | `title` | `str` | required |
    | `done` | `bool` | `False` |
    | `created_at` | `datetime` | required |
    | `due_at` | `datetime \| None` | `None` |

    One `field_validator` on `created_at` and `due_at` passes every value that is not `None`
    through `ensure_utc`, so both fields always hold aware UTC datetimes.
*   `Task.is_overdue(self, now: datetime | None = None) -> bool` is `False` when the task is done
    or has no `due_at`; otherwise it is `due_at < ensure_utc(now)`, with `now` defaulting to the
    current UTC time.
*   A `field_validator` on `title` raises `ValueError` when `title.strip()` is empty, so an empty
    title and a title of only whitespace each raise `pydantic.ValidationError`. A valid title is
    stored as given: it is not stripped. `@produces: SD-01/Task.title_not_blank`

### 4.3 Storage (`storage.py`)

The schema is exactly this, executed on every open:

```sql
CREATE TABLE IF NOT EXISTS tasks (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    title      TEXT    NOT NULL,
    done       INTEGER NOT NULL DEFAULT 0,
    created_at TEXT    NOT NULL,
    due_at     TEXT
)
```

*   **Datetime columns.** `created_at` and `due_at` hold the UTC value formatted as
    `%Y-%m-%dT%H:%M:%S.%f+00:00`, always with six fractional digits, and are read back with `@produces: SD-01/storage.datetime_text`
    `datetime.fromisoformat`. `done` holds `0` or `1`.
*   **`TaskStore(path: str | Path)`** is an async context manager. `__aenter__` opens one
    `aiosqlite` connection to `str(path)`, sets `row_factory = aiosqlite.Row`, executes the schema,
    commits, and returns the store. When opening the connection, executing the schema or committing
    raises any exception, `BaseException` included (an `asyncio.CancelledError` too), `__aenter__`
    first closes the connection (`await connection.close()`, which returns at once when the open
    itself failed), then re-raises that exception only after that connection's `aiosqlite` worker
    thread has ended: the `Connection` that `aiosqlite.connect` returns holds it as `_thread`,
    joined off the event loop (for example `await asyncio.to_thread(connection._thread.join, 5)`). `__aexit__` closes the connection and
    clears it on every exit path, so `.db` raises once the `async with` block has exited.
*   **`TaskStore.db`** is a property that returns the open connection, and raises
    `RuntimeError("TaskStore is not open; use 'async with'")` when the store is not open. `@produces: SD-01/TaskStore.db`
*   **Methods**, all `async`; each that writes commits before it returns:

    | method | behaviour |
    |---|---|
    | `add(title: str, due_at: datetime \| None = None) -> Task` | Validates `title` and `due_at` by building a `Task` before any SQL runs, so a `pydantic.ValidationError` propagates and no row is written. Sets `created_at` to the current UTC time, inserts the row with `done = 0`, and returns the task read back from the database. |
    | `get(task_id: int) -> Task \| None` | The task with that id, or `None`. |
    | `list(overdue: bool = False, now: datetime \| None = None) -> list[Task]` | Every task, ordered by `id`. With `overdue=True`, only the tasks with `done = 0`, a `due_at`, and `due_at` earlier than `now` (default: the current UTC time), ordered by `due_at` and then `id`; the comparison is made in SQL on the stored text. |
    | `mark_done(task_id: int) -> Task \| None` | Sets `done = 1` and returns the updated task; returns `None` when no task has that id. Marking a done task done again returns it, still done. |
    | `remove(task_id: int) -> bool` | Deletes the task; `True` if a row was deleted, `False` if none had that id. |

*   **Ids** are assigned by SQLite (`AUTOINCREMENT`) and never reused after a delete. `@produces: SD-01/storage.ids_not_reused`

### 4.4 Command-Line Interface (`cli.py`)

**Constants and helpers:**

*   `DEFAULT_DB = "todo.db"`, a path relative to the current directory.
*   `class CliError(Exception)` — a user-facing runtime error.
*   `iso_datetime(text: str) -> datetime` returns `datetime.fromisoformat(text)`; on `ValueError` it
    raises `argparse.ArgumentTypeError(f"invalid ISO-8601 datetime: {text!r} (example: 2030-01-31T17:00 or 2030-01-31T17:00:00+02:00)")`. `@produces: SD-01/cli.iso_datetime`
    When the parsed value is one `ensure_utc` cannot convert (it raises `ValueError` or
    `OverflowError`, as for a time that falls before year 1 or after year 9999 in UTC), or one whose
    UTC instant, as `ensure_utc` gives it, is before `1000-01-02T00:00:00+00:00` or not before
    `9999-12-31T00:00:00+00:00`,
    `iso_datetime` raises `argparse.ArgumentTypeError(f"due time out of range: {text!r}")`. Every
    due time it accepts can therefore be shown in any local time zone, and its year, in UTC and in
    any local time zone, has four digits. The value it returns is
    `datetime.fromisoformat(text)` unconverted: an aware value keeps its offset, and a naive value
    stays naive.

**`parse_arguments(argv: list[str] | None = None) -> argparse.Namespace`** builds the parser and `@produces: SD-01/cli.parse_arguments`
returns `parser.parse_args(argv)`. The parser:

*   `prog="todo"`, `description="A small to-do list."`
*   a global option `--db`, `default=DEFAULT_DB`, `metavar="PATH"`,
    help `SQLite database file (default: todo.db in the current directory)`. It is given before
    the command.
*   subcommands with `dest="command"`, `required=True`, `metavar="COMMAND"`:

    | command | help | arguments |
    |---|---|---|
    | `add` | `add a task` | positional `title` (help `task title`); `--due`, `type=iso_datetime`, `metavar="DATETIME"`, help `due time, ISO-8601 (times without a UTC offset are local time)` |
    | `list` | `list tasks` | `--overdue`, `action="store_true"`, help `only tasks that are not done and past due` |
    | `done` | `mark a task as done` | positional `id`, `type=int` |
    | `rm` | `remove a task` | positional `id`, `type=int` |

**`format_tasks(tasks: Sequence[Task]) -> str`** renders the list table: `@produces: SD-01/cli.format_tasks`

*   No tasks: exactly `No tasks.`
*   Otherwise a header line, then one line per task in the order given, joined by `\n` with no
    trailing newline. Each line is four cells separated by two spaces:
    1.  `ID` — the id, right-aligned to the width of the longest id or of `ID`, whichever is wider;
    2.  `S` — one character: `x` for a done task, `!` for an overdue one (`Task.is_overdue()`),
        a space otherwise;
    3.  `DUE` — `due_at` in local time as `%Y-%m-%d %H:%M`, or `-` when there is none,
        left-aligned to the width of the longest such cell or of `DUE`, whichever is wider;
    4.  `TITLE` — the title as stored.
*   The header is `ID`, `S`, `DUE` and `TITLE`, laid out by the same rule.

With the local time zone UTC, the tasks `1` (`Write report`, due `2030-01-31T17:00`, not done)
and `2` (`Buy milk`, no due time, not done) render as exactly:

```text
ID  S  DUE               TITLE
 1     2030-01-31 17:00  Write report
 2     -                 Buy milk
```

**`async def run(args: argparse.Namespace) -> str`** opens one `TaskStore(args.db)` with
`async with`, carries out the command, and returns the text to print:

| command | output | error |
|---|---|---|
| `add` | `Added task {id}: {title}` | a `ValidationError` from the store becomes `CliError("title must not be empty")` |
| `list` | `format_tasks(await store.list(overdue=args.overdue))` | — |
| `done` | `Completed task {id}: {title}` | no such id: `CliError(f"no task with id {id}")` |
| `rm` | `Removed task {id}` | no such id: `CliError(f"no task with id {id}")` |

For `done` and `rm`, an `id` outside SQLite's integer range, `-2**63` to `2**63 - 1`, is an id with
no task: `run` raises `CliError(f"no task with id {id}")` without passing it to the store.

**`main(argv: list[str] | None = None) -> int`** is synchronous. It calls
`parse_arguments(argv)`, then `output = asyncio.run(run(args))` inside a `try` that catches:

*   `CliError`: prints `todo: error: {exc}` to standard error and returns `1`; `@produces: SD-01/cli.main_errors`
*   `sqlite3.Error`: prints `todo: error: cannot use database {args.db!r}: {exc}` to `@produces: SD-01/cli.main_db_error`
    standard error and returns `1`.

Then, outside that `try`, it calls `print(output, flush=True)` and returns `0`. When that `print`
raises `BrokenPipeError` (standard output was closed by its reader), `main` points standard output at
the null device, `os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())`, prints nothing to
standard error, and returns `1`. `@produces: SD-01/cli.main_broken_pipe`

An invalid command line is argparse's: it prints the usage and its message to standard error and
raises `SystemExit(2)`, which `main` does not catch. No other exception is caught: `main` catches
`CliError` and `sqlite3.Error` around `run`, `BrokenPipeError` around the `print`, and nothing else.

**Exit status:** `0` on success; `1` for an unknown task id, a title that is empty after stripping
whitespace, an unusable database file, or a standard output closed by its reader while `main`
prints; `2` for an
invalid command line, a due time that is not ISO-8601 included, and one out of range.

### 4.5 Entry Points (`__main__.py`, `cli.py`)

*   `pyproject.toml`'s `[project.scripts]` entry `todo = "todo.cli:main"` (§4.1) is the `todo`
    command; the integer `main` returns is the process's exit status.
*   `src/todo/__main__.py` is exactly: `@produces: SD-01/entry.module_main`

    ```python
    import sys

    from .cli import main

    sys.exit(main())
    ```

---

## 5. Core Requirements

### 5.1 Time

A due time given without a UTC offset is local time. Every datetime is stored in UTC and shown in
local time. "Now" is the current UTC time, read when it is needed.

### 5.2 Databases in Tests

A test opens a database only as `":memory:"` or as a file under `tmp_path`. A test of the default
database first runs `monkeypatch.chdir(tmp_path)`. Running the suite leaves no `todo.db` in the
directory it runs from.

### 5.3 The Local Time Zone in Tests

A test that depends on the local time zone fixes it with a fixture of this form, where the zone
is `Etc/GMT-2` for the fixed zone and `UTC` where a test says so:

```python
@pytest.fixture
def fixed_zone(monkeypatch):
    monkeypatch.setenv("TZ", "Etc/GMT-2")
    time.tzset()
    yield
    monkeypatch.undo()
    time.tzset()
```

The teardown removes the override first and calls `time.tzset()` after it, so no later test runs in
the fixed zone. The **fixed zone** is `Etc/GMT-2` (UTC+2, no daylight saving): in it, a naive
`2030-01-01T12:00` is `2030-01-01T10:00Z`, and `2030-01-31T17:00Z` shows as `2030-01-31 19:00`.

---

## 6. Anti-Patterns (binary proscriptions)

Each is carried by the REQUIRED test or gate step named beside it.

*   **A blank title.** A title of only whitespace is rejected like an empty one (§7.1 #3, #5, #19).
*   **A row written for an invalid task.** `add` validates before any SQL (§7.1 #5).
*   **A reused id.** Ids come from `AUTOINCREMENT` (§7.1 #6).
*   **Stored datetimes in another form.** Every stored value is the §4.3 text, six fractional
    digits and a `+00:00` suffix (§7.1 #11); a value never drops its fraction (§7.1 #10).
*   **A store usable after it closes.** `.db` raises once `async with` exits, by any path
    (§7.1 #16).
*   **`main` catching argparse's `SystemExit`.** An invalid command line exits `2` through
    argparse (§7.1 #17, #27).
*   **A traceback for a runtime error of §4.4's exit table.** Each is one `todo: error: …` line
    (§7.1 #18, #19, #20, #32). A due time out of range is refused by argparse, with no traceback
    (§7.1 #33).
*   **`main` catching any other exception.** An exception from `run` that is not `CliError` or
    `sqlite3.Error`, and one from the `print` that is not `BrokenPipeError`, propagates out of
    `main` (§7.1 #30).
*   **A closed standard output reported as an error.** It ends `main` quietly with `1` (§7.1 #34).
*   **An error naming the wrong argument.** A due time out of range is refused as a due time, not
    as a title (§7.1 #33).
*   **A due time that cannot be shown.** Every due time `add` accepts can be stored, read back and
    listed in any local time zone, on Linux and macOS (§7.1 #26, #33).
*   **A module beyond §2's list.** `src/todo/` holds exactly `__init__.py`, `__main__.py`,
    `cli.py`, `models.py` and `storage.py`, and no other module (§7.2 step 7).

---

## 7. Acceptance Criteria

### 7.1 Automated Verification

Each item is a REQUIRED test, stated by the property it asserts. "In the fixed zone" means under
§5.3's `Etc/GMT-2`.

**Model (`tests/test_models.py`):**

1.  In the fixed zone, `ensure_utc` returns an aware datetime with `utcoffset() == timedelta(0)`:
    for an aware input at `+02:00`, the same instant; for the naive `2030-01-01T12:00`, exactly
    `2030-01-01T10:00Z`. A `Task` constructed directly with `created_at` and `due_at` both given at
    `+02:00` holds each as the same instant with `utcoffset() == timedelta(0)`.
2.  In the fixed zone, `Task.is_overdue()` (with no `now`) is `True` for a task due an hour ago, and `False` for the same task done,
    for a task with no due time, and for a task due an hour from now. With `now` given, a task due
    at `d` has `is_overdue(now=d)` `False`, and `is_overdue(now=…)` `True` for the instant one
    microsecond after `d` given at `+02:00`.
3.  `Task(id=1, title=…, created_at=…)` raises `pydantic.ValidationError` for each of the titles
    `""`, `"   "` and `"\t\n"`; with the title `" a "` it is valid and its `title` is `" a "`.
4.  `Task(id=1, title="t")`, with no `created_at`, raises `pydantic.ValidationError`.

**Storage (`tests/test_storage.py`):**

5.  `add("")` and `add("   ")` each raise `pydantic.ValidationError`, and `list()` afterwards is
    `[]`.
6.  After adding `a` and `b` and removing task `2`, adding `c` returns id `3`.
7.  `add("buy milk")` returns id `1`, the title, `done is False`, `due_at is None`, and a
    `created_at` within five seconds of now; `get(1)` equals it; `get(99) is None`.
8.  A task added through one `TaskStore` on a `tmp_path` file is listed, with its title and due
    time, through a second `TaskStore` opened on the same file after the first was closed.
9.  In the fixed zone, a due time at `+02:00` reads back equal to the input with a UTC offset of
    zero, and the naive due time `2030-01-01T12:00` reads back as exactly `2030-01-01T10:00Z`.
10. With due times `base` and `base + 500 ms`, `list(overdue=True, now=base + 100 ms)` returns only
    the first; `list(overdue=True, now=base)` returns neither, since a task due exactly at `now` is
    not overdue; and `now` given as the instant `base + 100 ms` at `+02:00` returns only the first.
11. After adding a task due `2030-01-01T00:00:00Z`, `SELECT due_at, created_at FROM tasks` through
    `store.db` returns a `due_at` of exactly `2030-01-01T00:00:00.000000+00:00`, and a `created_at`
    that matches `^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{6}\+00:00$`.
12. Of seven tasks — no due time; due yesterday; due tomorrow; due yesterday and done; due 31 days
    ago; and two due at the same instant three days ago — `list()` returns ids
    `[1, 2, 3, 4, 5, 6, 7]` and `list(overdue=True)` returns `[5, 6, 7, 2]`.
13. In the fixed zone, with no `now` given, `list(overdue=True)` includes a task due one minute ago and leaves out a
    task due one hour from now.
14. `mark_done(1)` returns the task with `done is True`, `get(1).done is True`, `mark_done(1)`
    again returns it done, and `mark_done(42) is None`.
15. `remove(1)` is `True`, a second `remove(1)` is `False`, and `list()` is then `[]`.
16. `TaskStore(path).db` raises `RuntimeError("TaskStore is not open; use 'async with'")`, compared
    by type and message, on a store that was never opened, after its `async with` block exits
    normally, and after its `async with` block exits by an exception raised inside it. With
    `aiosqlite.core._connection_worker_thread` patched so that its queue's `get` sleeps `0.3` s
    before returning each item after the first, `asyncio.run` of
    `async with TaskStore(<tmp_path>/nope/x.db)` raises `sqlite3.Error`, and when it has raised,
    every thread then alive was already alive before that `asyncio.run` began. With nothing
    patched, `asyncio.run` of `async with TaskStore(<tmp_path>/bad.db)`, where `bad.db` holds
    exactly `not a database\n`, raises `sqlite3.DatabaseError`, and when it has raised, every
    thread then alive was already alive before that `asyncio.run` began. With the worker patched as
    in the first clause, `asyncio.run` of a coroutine that starts a task running
    `async with TaskStore(<tmp_path>/x.db)`, cancels it after `0.05` s and awaits it raises
    `asyncio.CancelledError`, and when it has raised, every thread then alive was already alive
    before that `asyncio.run` began.

**Command line (`tests/test_cli.py`)**, each through `main([...])` on a `tmp_path` database
unless it says otherwise:

17. `main(["--db", db, "add", "x", "--due", "next tuesday"])` raises `SystemExit` with code `2`,
    and standard error ends with
    `invalid ISO-8601 datetime: 'next tuesday' (example: 2030-01-31T17:00 or 2030-01-31T17:00:00+02:00)\n`.
18. `done 7` and `rm 7` on an empty database each return `1` with standard error exactly
    `todo: error: no task with id 7\n`; and `CliError` is a subclass of `Exception`.
19. `add ""` and `add "   "` each return `1` with standard error exactly
    `todo: error: title must not be empty\n`, and `list` afterwards prints exactly `No tasks.`
20. `--db <tmp_path>/nope/x.db list` (a directory that does not exist) returns `1`; standard
    error is one line ending in `\n`, which starts with `f"todo: error: cannot use database {path!r}: "`,
    where `path` is the string given to `--db`, and holds no `Traceback`.
21. `add "write tests"` prints `Added task 1: write tests`; `done 1` prints
    `Completed task 1: write tests`; `list` then shows `x` in the `S` cell; `rm 1` prints
    `Removed task 1`; `list` then prints exactly `No tasks.`; each returns `0`.
22. In the zone `UTC` (set as §5.3 sets the fixed zone), after `add "Write report" --due
    2030-01-31T17:00` and `add "Buy milk"`, `main(["--db", db, "list"])` returns `0` and prints
    exactly §4.4's example table and a newline.
23. In the fixed zone, `list` over one task due `2030-01-31T17:00:00Z` shows `2030-01-31 19:00`
    in its `DUE` cell.
24. Over a past-due task, a future task, a past-due done task and an undated task:
    `list --overdue` prints only the past-due task's title; `list` shows `!` in the past-due task's
    `S` cell, `x` in the done task's, and a space in the future and undated tasks'.
25. `format_tasks` over two undated tasks with ids `7` and `100` and titles `a` and `b` returns
    exactly `" ID  S  DUE  TITLE\n  7     -    a\n100     -    b"`.
26. In the fixed zone, `--due` accepts `2030-01-01T10:00:00+02:00`, `2030-01-01T10:00:00Z`,
    `2030-01-01`, `9999-12-30T23:59:59Z`, `9999-12-30T23:59:59.999999Z` and `1000-01-02T00:00:00Z`,
    each returning `0`, and `list` then returns `0`. Called directly,
    `iso_datetime("2030-01-01T12:00:00+02:00")` returns a value whose `utcoffset()` is
    `timedelta(hours=2)`, and `iso_datetime("2030-01-01T12:00")` returns a naive value.
27. After `monkeypatch.chdir(tmp_path)`, `main([])` raises `SystemExit` with code `2`, and standard
    error contains `the following arguments are required: COMMAND`.
28. After `monkeypatch.chdir(tmp_path)`, `main(["add", "here"])` returns `0` and creates
    `tmp_path / "todo.db"`.
29. `python -m todo --db <tmp_path file> add hi`, run as a subprocess of `sys.executable` with
    `cwd=tmp_path` and `timeout=10`, exits `0` with `Added task 1: hi` on standard output.
30. With `TaskStore.list` patched to raise each of `KeyError("k")`,
    `PermissionError(errno.EACCES, "denied")` and `BrokenPipeError(errno.EPIPE, "pipe")`,
    `main(["--db", db, "list"])` raises that same exception. With `sys.stdout` replaced by an object
    whose `write` raises `OSError(errno.ENOSPC, "No space left on device")` and whose `fileno()`
    returns the descriptor of an open file under `tmp_path`, `main(["--db", db, "list"])` raises
    an `OSError` whose `errno` is `errno.ENOSPC`.
31. With `COLUMNS=200` in the environment, `parse_arguments(["--help"])` raises `SystemExit` with
    code `0`, and its standard output contains `usage: todo `, `--db PATH`, `A small to-do list.`,
    the `--db` help and the four subcommand helps of §4.4; `parse_arguments(["add", "--help"])`
    output contains `--due DATETIME`, `task title` and the `--due` help;
    `parse_arguments(["list", "--help"])` output contains the `--overdue` help.
32. On an empty database, `done 99999999999999999999`, `rm 9223372036854775808` and
    `rm -9223372036854775809` each return `1` with standard error exactly `todo: error: no task with id <the id as given>\n`, and no
    `Traceback`; `done 9223372036854775807` returns `1` with the same line for its id.
33. In the fixed zone, for `value` each of `0001-01-01T00:30`, `9999-12-31T23:30:00-01:00`,
    `9999-12-31T00:00:00Z`, `1000-01-01T23:59:59Z`, `1000-01-01T23:59:59.999999Z` and
    `1000-01-02T01:00`,
    `main(["--db", db, "add", "x", "--due", value])` raises `SystemExit` with code `2`, standard
    error contains `f"due time out of range: {value!r}"` and not `title must not be empty`, and
    `list` afterwards prints exactly `No tasks.`
34. `python -m todo --db <tmp_path file> list`, run as a subprocess of `sys.executable` with
    `cwd=tmp_path`, `timeout=10`, and standard output the write end of an `os.pipe()` whose read end
    was closed before the run, exits `1` with empty standard error.

### 7.2 End-of-Directive Gate (BLOCKING)

Every step runs host-direct from the build root, with standard input from `/dev/null` and a
timeout on every subprocess. No step needs the Operator.

1.  **The suite passes.** `.venv/bin/pytest -v < /dev/null` exits `0`, and its summary has at
    least one passed test and zero failed, errors, skipped, xfailed and xpassed.
2.  **The suite leaves no default database.** After step 1, the build root holds no `todo.db`.
3.  **The README walkthrough.** In a new empty temporary directory, with `TZ=UTC` in the
    environment, the build's `.venv/bin/todo` runs each command below in order. Each exits `0`,
    and its standard output is exactly the text beside it:

    | command | standard output |
    |---|---|
    | `todo add "Write report" --due 2030-01-31T17:00` | `Added task 1: Write report\n` |
    | `todo add "Buy milk"` | `Added task 2: Buy milk\n` |
    | `todo list` | the §4.4 example table, then `\n` |
    | `todo done 2` | `Completed task 2: Buy milk\n` |
    | `todo --db work.db list --overdue` | `No tasks.\n` |
    | `todo rm 1` | `Removed task 1\n` |

    Afterwards the directory holds `todo.db` and `work.db`.
4.  **Error exits.** In a new empty temporary directory, `.venv/bin/todo`:
    *   `done 9` exits `1`, standard error exactly `todo: error: no task with id 9\n`;
    *   `add ""` exits `1`, standard error exactly `todo: error: title must not be empty\n`;
    *   `add "   "` exits `1`, standard error exactly `todo: error: title must not be empty\n`;
    *   `add x --due tomorrow` exits `2`, standard error ends with
        `invalid ISO-8601 datetime: 'tomorrow' (example: 2030-01-31T17:00 or 2030-01-31T17:00:00+02:00)\n`;
    *   with no arguments exits `2`, standard error contains
        `the following arguments are required: COMMAND`;
    *   `--db nope/x.db list` exits `1`, standard error is one line ending in `\n`, which starts
        with `todo: error: cannot use database 'nope/x.db': ` and holds no `Traceback`;
    *   `--db notes.txt list`, with `notes.txt` first written in that directory to hold exactly
        `not a database\n`, exits `1` within `10` s, standard error is one line ending in `\n`, which
        starts with `todo: error: cannot use database 'notes.txt': ` and holds no `Traceback`;
    *   `done 99999999999999999999` exits `1`, standard error exactly
        `todo: error: no task with id 99999999999999999999\n`.

    Record each as its own row.
5.  **`python -m todo`.** `.venv/bin/python -m todo --db <temp dir>/m.db add hi`, run with the
    temporary directory as its working directory, exits `0` with standard output exactly
    `Added task 1: hi\n`.
6.  **The version.** `.venv/bin/python -c "import importlib.metadata as m, todo; print(todo.__version__ == m.version('todo'))"`
    prints `True`.
7.  **The package's modules.** The `*.py` files directly under `src/todo/` are exactly
    `__init__.py`, `__main__.py`, `cli.py`, `models.py` and `storage.py`, and `src/todo/` holds no
    subdirectory other than `__pycache__`.

8.  **The fixed files.** `pyproject.toml` is byte-identical to its copy in the build's first
    commit (`git show $(git rev-list --max-parents=0 HEAD):pyproject.toml`), and that copy is
    byte-identical to §4.1's block except for its `version = "…"` line. `src/todo/__init__.py` is
    byte-identical to §4.1's block, and `src/todo/__main__.py` to §4.5's block without the four
    spaces that indent it in its list item. Each comparison reads the files as bytes, so a change of
    line ending fails it.

**Overall:** PASS when every step passes.

---

## 8. Structure

Total: **2 milestones**.

*   **M1 — Package, Model and Storage** (Covers §4.1 + §4.2 + §4.3): `pyproject.toml`,
    `src/todo/__init__.py`, `models.py`, `storage.py`. Tests: `tests/test_models.py`,
    `tests/test_storage.py` (§7.1 #1–#16).
*   **M2 — Command-Line Interface** (Covers §4.4 + §4.5): `cli.py`, `__main__.py`. Tests:
    `tests/test_cli.py` (§7.1 #17–#34).

The per-milestone plan is in `SD_01_Todo_CLI.golden.md`.
