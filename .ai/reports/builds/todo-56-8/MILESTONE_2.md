### Milestone 2: Command-Line Interface

**Objective:**
Implement the user-facing command-line interface and entry points for `todo`, providing command parsing, formatted tabular output, execution handling, and entry point execution backed by the `TaskStore` and `Task` model.

**Strategic Context:**
*   **Current State:** Milestone 1 established `pyproject.toml`, package metadata in `src/todo/__init__.py`, the Pydantic data model and time utilities in `src/todo/models.py`, and the asynchronous SQLite storage engine in `src/todo/storage.py`, verified by `tests/test_models.py` and `tests/test_storage.py`.
*   **Target State:** Complete CLI commands (`add`, `list`, `done`, `rm`) in `src/todo/cli.py` and the module entry point in `src/todo/__main__.py`, verified by the complete test suite in `tests/test_cli.py` covering acceptance criteria §7.1 #17–#34.

---

### Specification: CLI Module (`src/todo/cli.py`)
**Target File(s):** `src/todo/cli.py`

*   **Constants and Exceptions:**
    *   `DEFAULT_DB = "todo.db"` — path relative to the current working directory.
    *   `class CliError(Exception)` — represents user-facing runtime errors.

*   **Helper `iso_datetime`:**
    *   Signature: `iso_datetime(text: str) -> datetime`
    *   Parses `text` using `datetime.fromisoformat(text)`.
    *   On `ValueError`, raises:
        `argparse.ArgumentTypeError(f"invalid ISO-8601 datetime: {text!r} (example: 2030-01-31T17:00 or 2030-01-31T17:00:00+02:00)")`
    *   Range validation: When the parsed datetime is one `ensure_utc` cannot convert (raising `ValueError` or `OverflowError`, e.g., for times falling before year 1 or after year 9999 in UTC), OR when its UTC instant as returned by `ensure_utc` is before `1000-01-02T00:00:00+00:00` or not before `9999-12-31T00:00:00+00:00`, `iso_datetime` raises:
        `argparse.ArgumentTypeError(f"due time out of range: {text!r}")`
    *   Return value: Returns `datetime.fromisoformat(text)` unconverted (an aware datetime preserves its timezone offset; a naive datetime remains naive).

*   **Argument Parsing `parse_arguments`:**
    *   Signature: `parse_arguments(argv: list[str] | None = None) -> argparse.Namespace`
    *   Parser configuration: `prog="todo"`, `description="A small to-do list."`
    *   Global option (must precede subcommands):
        `--db`, `default=DEFAULT_DB`, `metavar="PATH"`, `help="SQLite database file (default: todo.db in the current directory)"`
    *   Subparser configuration: `dest="command"`, `required=True`, `metavar="COMMAND"`
    *   Subcommands and options:
        *   `add`: `help="add a task"`, positional argument `title` (`help="task title"`), option `--due` (`type=iso_datetime`, `metavar="DATETIME"`, `help="due time, ISO-8601 (times without a UTC offset are local time)"`).
        *   `list`: `help="list tasks"`, option `--overdue` (`action="store_true"`, `help="only tasks that are not done and past due"`).
        *   `done`: `help="mark a task as done"`, positional argument `id` (`type=int`).
        *   `rm`: `help="remove a task"`, positional argument `id` (`type=int`).

*   **Table Rendering `format_tasks`:**
    *   Signature: `format_tasks(tasks: Sequence[Task]) -> str`
    *   Empty list: If `tasks` is empty, returns exactly `"No tasks."`
    *   Non-empty list: Returns a header line followed by one line per task in the order given, joined with `\n` and no trailing newline.
    *   Columns are separated by two spaces (`"  "`):
        1.  `ID`: Task id right-aligned to the width of the longest id or the width of `"ID"` (2 chars), whichever is wider.
        2.  `S`: Status character (1 char): `"x"` for done (`task.done is True`), `"!"` for overdue (`task.is_overdue()`), `" "` (single space) otherwise.
        3.  `DUE`: Due date rendered in the local time zone formatted as `%Y-%m-%d %H:%M`, or `"-"` if `due_at is None`, left-aligned to the width of the longest formatted due string or the width of `"DUE"` (3 chars), whichever is wider.
        4.  `TITLE`: Stored task title unpadded.
    *   Header line: `"ID"`, `"S"`, `"DUE"`, `"TITLE"` formatted using the exact same cell width calculations.
    *   Example format (in UTC):
        ```text
        ID  S  DUE               TITLE
         1     2030-01-31 17:00  Write report
         2     -                 Buy milk
        ```

*   **Command Execution `run`:**
    *   Signature: `async def run(args: argparse.Namespace) -> str`
    *   Opens `TaskStore(args.db)` using `async with`.
    *   Dispatches based on `args.command`:
        *   `add`: Calls `await store.add(title=args.title, due_at=args.due)`. If `pydantic.ValidationError` is raised by `store.add`, catches it and raises `CliError("title must not be empty")`. On success, returns `f"Added task {task.id}: {task.title}"`.
        *   `list`: Calls `await store.list(overdue=args.overdue)` and returns `format_tasks(...)`.
        *   `done`: Validates integer range first: if `args.id < -2**63` or `args.id > 2**63 - 1`, raises `CliError(f"no task with id {args.id}")` without querying the store. Otherwise calls `await store.mark_done(args.id)`. If returned task is `None`, raises `CliError(f"no task with id {args.id}")`. On success, returns `f"Completed task {task.id}: {task.title}"`.
        *   `rm`: Validates integer range first: if `args.id < -2**63` or `args.id > 2**63 - 1`, raises `CliError(f"no task with id {args.id}")` without querying the store. Otherwise calls `await store.remove(args.id)`. If returned boolean is `False`, raises `CliError(f"no task with id {args.id}")`. On success, returns `f"Removed task {args.id}"`.

*   **Synchronous Entry Point `main`:**
    *   Signature: `main(argv: list[str] | None = None) -> int`
    *   Calls `parse_arguments(argv)`.
    *   Executes `output = asyncio.run(run(args))` inside a `try` block that catches only:
        *   `CliError`: prints `f"todo: error: {exc}"` to `sys.stderr` and returns `1`.
        *   `sqlite3.Error`: prints `f"todo: error: cannot use database {args.db!r}: {exc}"` to `sys.stderr` and returns `1`.
    *   Outside the `try` block, prints output via `print(output, flush=True)` and returns `0`.
    *   Catches `BrokenPipeError` around the `print`: if raised, executes `os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())`, writes nothing to `sys.stderr`, and returns `1`.
    *   Binary Prohibitions:
        *   Do NOT catch `SystemExit` from argparse: invalid CLI arguments exit code `2` through argparse.
        *   Do NOT catch any other exception: unhandled errors (e.g., `KeyError`, `PermissionError`, or non-pipe `OSError`) must propagate out of `main`.

---

### Specification: Executable Module Entry Point (`src/todo/__main__.py`)
**Target File(s):** `src/todo/__main__.py`

*   Must contain exactly the following content:
    ```python
    import sys

    from .cli import main

    sys.exit(main())
    ```

---

### Specification: CLI Test Suite (`tests/test_cli.py`)
**Target File(s):** `tests/test_cli.py`

*   All CLI tests invoke `main([...])` against a database under `tmp_path` unless explicitly testing default database behavior.
*   Time zone manipulation tests must use the isolation fixture specified in Contract §5.3:
    ```python
    @pytest.fixture
    def fixed_zone(monkeypatch):
        monkeypatch.setenv("TZ", "Etc/GMT-2")
        time.tzset()
        yield
        monkeypatch.undo()
        time.tzset()
    ```
*   Test implementations must directly assert acceptance criteria §7.1 #17–#34.

---

**Acceptance Criteria:**

1.  `main(["--db", db, "add", "x", "--due", "next tuesday"])` raises `SystemExit` with code `2`, and standard error ends with `invalid ISO-8601 datetime: 'next tuesday' (example: 2030-01-31T17:00 or 2030-01-31T17:00:00+02:00)\n`.
2.  `done 7` and `rm 7` on an empty database each return `1` with standard error exactly `todo: error: no task with id 7\n`.
3.  `add ""` and `add "   "` each return `1` with standard error exactly `todo: error: title must not be empty\n`, and `list` afterwards prints exactly `No tasks.`
4.  `--db <tmp_path>/nope/x.db list` (a directory that does not exist) returns `1`; standard error is one line ending in `\n`, which starts with `f"todo: error: cannot use database {path!r}: "` where `path` is the string given to `--db`, and contains no `Traceback`.
5.  `add "write tests"` prints `Added task 1: write tests`; `done 1` prints `Completed task 1: write tests`; `list` then shows `x` in the `S` cell; `rm 1` prints `Removed task 1`; `list` then prints exactly `No tasks.`; each returns `0`.
6.  In the zone `UTC` (configured via the time zone fixture), after `add "Write report" --due 2030-01-31T17:00` and `add "Buy milk"`, `main(["--db", db, "list"])` returns `0` and prints exactly the example table:
    ```text
    ID  S  DUE               TITLE
     1     2030-01-31 17:00  Write report
     2     -                 Buy milk
    ```
    followed by a newline.
7.  In the fixed zone (`Etc/GMT-2`), `list` over one task due `2030-01-31T17:00:00Z` shows `2030-01-31 19:00` in its `DUE` cell.
8.  Over a past-due task, a future task, a past-due done task and an undated task: `list --overdue` prints only the past-due task's title; `list` shows `!` in the past-due task's `S` cell, `x` in the done task's, and a space in the future and undated tasks'.
9.  `format_tasks` over two undated tasks with ids `7` and `100` and titles `a` and `b` returns exactly `" ID  S  DUE  TITLE\n  7     -    a\n100     -    b"`.
10. In the fixed zone, `--due` accepts `2030-01-01T10:00:00+02:00`, `2030-01-01T10:00:00Z`, `2030-01-01`, `9999-12-30T23:59:59Z`, `9999-12-30T23:59:59.999999Z` and `1000-01-02T00:00:00Z`, each returning `0`, and `list` then returns `0`. Called directly, `iso_datetime("2030-01-01T12:00:00+02:00")` returns a datetime whose `utcoffset()` is `timedelta(hours=2)`, and `iso_datetime("2030-01-01T12:00")` returns a naive datetime.
11. After `monkeypatch.chdir(tmp_path)`, `main([])` raises `SystemExit` with code `2`, and standard error contains `the following arguments are required: COMMAND`.
12. After `monkeypatch.chdir(tmp_path)`, `main(["add", "here"])` returns `0` and creates `tmp_path / "todo.db"`.
13. `python -m todo --db <tmp_path file> add hi`, run as a subprocess of `sys.executable` with `cwd=tmp_path` and `timeout=10`, exits `0` with `Added task 1: hi` on standard output.
14. With `TaskStore.list` patched to raise each of `KeyError("k")`, `PermissionError(errno.EACCES, "denied")` and `BrokenPipeError(errno.EPIPE, "pipe")`, `main(["--db", db, "list"])` raises that same exception. With `sys.stdout` replaced by an object whose `write` raises `OSError(errno.ENOSPC, "No space left on device")` and whose `fileno()` returns the descriptor of an open file under `tmp_path`, `main(["--db", db, "list"])` raises an `OSError` whose `errno` is `errno.ENOSPC`.
15. With `COLUMNS=200` in the environment, `parse_arguments(["--help"])` raises `SystemExit` with code `0`, and its standard output contains `usage: todo `, `--db PATH`, `A small to-do list.`, the `--db` help and the four subcommand helps of §4.4; `parse_arguments(["add", "--help"])` output contains `--due DATETIME`, `task title` and the `--due` help; `parse_arguments(["list", "--help"])` output contains the `--overdue` help.
16. On an empty database, `done 99999999999999999999`, `rm 9223372036854775808` and `rm -9223372036854775809` each return `1` with standard error exactly `todo: error: no task with id <the id as given>\n`, and no `Traceback`; `done 9223372036854775807` returns `1` with the same line for its id.
17. In the fixed zone, for `value` each of `0001-01-01T00:30`, `9999-12-31T23:30:00-01:00`, `9999-12-31T00:00:00Z`, `1000-01-01T23:59:59Z`, `1000-01-01T23:59:59.999999Z` and `1000-01-02T01:00`, `main(["--db", db, "add", "x", "--due", value])` raises `SystemExit` with code `2`, standard error contains `f"due time out of range: {value!r}"` and not `title must not be empty`, and `list` afterwards prints exactly `No tasks.`
18. `python -m todo --db <tmp_path file> list`, run as a subprocess of `sys.executable` with `cwd=tmp_path`, `timeout=10`, and standard output the write end of an `os.pipe()` whose read end was closed before the run, exits `1` with empty standard error.

**Verification:**
*   **Goal:** Verify CLI parsing, database interactions, table formatting, error handling, process exit codes, and `python -m todo` module execution.
*   **Success Criteria:**
    *   All 18 automated tests in `tests/test_cli.py` (covering Contract §7.1 #17–#34) pass cleanly.
    *   The entire test suite (`tests/test_models.py`, `tests/test_storage.py`, and `tests/test_cli.py`) passes with zero failures.
    *   Package directory `src/todo/` contains exactly `__init__.py`, `__main__.py`, `cli.py`, `models.py`, and `storage.py`, with no additional modules created.
    *   No uncommitted database files (`todo.db`) remain in the repository root or project workspace after test suite execution.

## Carried from the directive

The text below is the directive's own, copied verbatim. Where it and the specification above differ, the text below governs. Each numbered case below is a test of every clause it states; a line above that names a case by number points to it and does not restate it.

2. **M2 - Command-Line Interface (Covers Contract §4.4 + §4.5).**
   `src/todo/cli.py` (`DEFAULT_DB`, `CliError`, `iso_datetime`, `parse_arguments`,
   `format_tasks`, `run`, `main`) and `src/todo/__main__.py`. Tests: `tests/test_cli.py`, holding
   Contract §7.1 #17–#34.
   *Must-carry:* the CLI signature pair is `parse_arguments(argv: list[str] | None = None) -> argparse.Namespace`
   and a synchronous `main(argv: list[str] | None = None) -> int` that runs
   `asyncio.run(run(args))`. `main` does not catch `SystemExit`: an invalid command line exits `2`
   through argparse.
   *Must-carry:* the error lines, each on standard error, each returning `1`. Asserted by
   equality: `todo: error: no task with id {id}` and `todo: error: title must not be empty`.
   Asserted by prefix, since `{exc}` is SQLite's wording, on a standard error that is that one line:
   `todo: error: cannot use database {args.db!r}: {exc}`, the prefix running through `{args.db!r}: `.
   *Must-carry:* an `id` outside `-2**63` to `2**63 - 1` is an id with no task: `run` raises
   `CliError(f"no task with id {id}")` before the store sees it. REQUIRED test, by property:
   `done 99999999999999999999`, above the range, and `rm -9223372036854775809`, below it, each
   return `1` with exactly that line and no `Traceback`.
   *Must-carry:* `main` prints the output with `print(output, flush=True)` outside the `try` that
   catches `CliError` and `sqlite3.Error`; it does not catch `OSError`. On `BrokenPipeError` from that
   `print` it runs `os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())` and returns `1`,
   printing nothing. REQUIRED test, by property: `python -m todo … list` with standard output a pipe
   whose read end is already closed exits `1` with empty standard error.
   *Must-carry:* `add "   "` fails exactly as `add ""` does: standard error
   `todo: error: title must not be empty`, exit `1`, no task added. REQUIRED test, by property:
   both return `1` with that line, and `list` then prints `No tasks.`
   *Must-carry:* `main` catches `CliError` and `sqlite3.Error` around `run`, `BrokenPipeError`
   around the `print`, and nothing else: a runtime error of §4.4's exit table is one
   `todo: error: …` line, and every other exception propagates. REQUIRED tests, by property: with
   `TaskStore.list` patched to raise `KeyError`, `PermissionError` or `BrokenPipeError`, `main`
   raises it; and an `OSError` with `errno.ENOSPC` from the `print` propagates out of `main`.
   *Must-carry:* the output lines `Added task {id}: {title}`, `Completed task {id}: {title}`,
   `Removed task {id}` and `No tasks.`
   *Must-carry:* the `--due` error text
   `invalid ISO-8601 datetime: {text!r} (example: 2030-01-31T17:00 or 2030-01-31T17:00:00+02:00)`,
   asserted whole; and a due time `ensure_utc` cannot convert, or whose UTC instant, as
   `ensure_utc` gives it, is before `1000-01-02T00:00:00+00:00` or not before
   `9999-12-31T00:00:00+00:00`, raises
   `argparse.ArgumentTypeError(f"due time out of range: {text!r}")`. `iso_datetime` returns
   `datetime.fromisoformat(text)` unconverted. REQUIRED test, by property: in `Etc/GMT-2`,
   `--due 0001-01-01T00:30`, whose conversion raises `ValueError`,
   `--due 9999-12-31T23:30:00-01:00`, whose conversion raises `OverflowError`, and
   `--due 9999-12-31T00:00:00Z`, inside a day of the upper end, `--due 1000-01-01T23:59:59Z` and
   `--due 1000-01-01T23:59:59.999999Z`, just before the lower bound, and `--due 1000-01-02T01:00`,
   a naive value whose UTC instant is `1000-01-01T23:00:00Z`, each
   exit `2` with `due time out of range: '<the value>'` and add no task; `9999-12-30T23:59:59Z`,
   `9999-12-30T23:59:59.999999Z` and `1000-01-02T00:00:00Z` are accepted, and `list` then returns
   `0`.
   *Must-carry:* the command-line tests of §7.1 run each through `main([...])` on a `tmp_path`
   database unless the test says otherwise.
   *Must-carry:* tests that depend on the local zone fix it with M1's fixture form:
   `monkeypatch.setenv("TZ", …)`, `time.tzset()`, `yield`, `monkeypatch.undo()`, `time.tzset()`.
   *Must-carry:* the list table: cells joined by two spaces; `ID` right-aligned, `DUE`
   left-aligned, each to its widest cell or header; `S` is `x`, `!` or a space; `DUE` is local
   time as `%Y-%m-%d %H:%M` or `-`. REQUIRED test, by property: with the local time zone UTC, the
   two tasks of §4.4's example, added through `main`, are listed by `main` exactly as its table:
   `"ID  S  DUE               TITLE\n 1     2030-01-31 17:00  Write report\n 2     -                 Buy milk"`
   and a newline.
   REQUIRED tests, by property: in
   `Etc/GMT-2`, a task due `2030-01-31T17:00:00Z` shows `2030-01-31 19:00`; `list` shows `!` for
   a past-due task, `x` for a done one and a space otherwise; and two undated tasks with ids `7`
   and `100` render as exactly `" ID  S  DUE  TITLE\n  7     -    a\n100     -    b"`.
   *Must-carry:* the parser's `prog`, metavars and help strings are the literals of §4.4. REQUIRED
   test, by property: with `COLUMNS=200`, `usage: todo `, `--db PATH`, `--due DATETIME` and each
   help string appear in the `--help` output of `todo`, `todo add` or `todo list`; and `main([])`
   reports `the following arguments are required: COMMAND`.
   *Must-carry:* `src/todo/` holds exactly `__init__.py`, `__main__.py`, `cli.py`, `models.py` and
   `storage.py`: `format_tasks` and the parser live in `cli.py`, and there is no other module.
   *Must-carry:* `--db` is a global option before the command, defaulting to `todo.db` in the
   current directory. REQUIRED test, by property: after `monkeypatch.chdir(tmp_path)`,
   `main(["add", "here"])` creates `tmp_path / "todo.db"`.
   *Must-carry:* REQUIRED test, by property: `python -m todo` run as a subprocess with
   `cwd=tmp_path` and `timeout=10` exits `0` and prints `Added task 1: hi`.
   **Budget:** ~200 lines, ~200s.
