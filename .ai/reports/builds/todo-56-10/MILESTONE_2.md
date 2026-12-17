### Milestone 2: Command-Line Interface

**Objective:**
Implement the user-facing command-line interface and entry points for the `todo` package, providing commands to add, list, complete, and remove tasks backed by SQLite storage, with robust argument validation, precise tabular output formatting, and comprehensive error handling.

**Strategic Context:**
*   **Current State:** M1 delivered the foundational package layout, datetime normalization via `ensure_utc`, the Pydantic `Task` model, and the asynchronous `TaskStore` SQLite persistence layer.
*   **Target State:** Complete CLI functionality exposing `todo` and `python -m todo` executable entry points supporting `--db`, `add`, `list`, `done`, and `rm` subcommands, strict ISO-8601 parsing and range validation, custom table formatting, and clean error reporting without tracebacks for expected errors.

---

### Specification: Executable Entry Point
**Target File(s):** `src/todo/__main__.py`

*   **Requirements:**
    *   `src/todo/__main__.py` must consist of exactly five lines:
        Line 1: `import sys`
        Line 2: (empty line)
        Line 3: `from .cli import main`
        Line 4: (empty line)
        Line 5: `sys.exit(main())`
    *   No other statements, imports, or boilerplate are permitted.

---

### Specification: Command-Line Interface Module
**Target File(s):** `src/todo/cli.py`

*   **Requirements:**
    *   **Module Scope & Constraints:**
        *   `src/todo/` must contain strictly `__init__.py`, `__main__.py`, `cli.py`, `models.py`, and `storage.py`. No additional modules or helper packages are permitted.
        *   `cli.py` must contain `DEFAULT_DB`, `CliError`, `iso_datetime`, `parse_arguments`, `format_tasks`, `run`, and `main`.
    *   **Constants:**
        *   `DEFAULT_DB = "todo.db"`: Default SQLite database path relative to the current working directory.
    *   **Custom Exceptions:**
        *   `class CliError(Exception)`: User-facing runtime error. Must be a direct subclass of `Exception`.
    *   **Helper `iso_datetime(text: str) -> datetime`:**
        *   Parses `text` using `datetime.fromisoformat(text)`.
        *   On `ValueError`: raises `argparse.ArgumentTypeError(f"invalid ISO-8601 datetime: {text!r} (example: 2030-01-31T17:00 or 2030-01-31T17:00:00+02:00)")`.
        *   Range validation: When the parsed datetime cannot be converted by `ensure_utc` (raising `ValueError` or `OverflowError`, e.g., falling outside years 1 to 9999 in UTC), or if its UTC instant calculated via `ensure_utc` is before `1000-01-02T00:00:00+00:00` or not before `9999-12-31T00:00:00+00:00`, it must raise `argparse.ArgumentTypeError(f"due time out of range: {text!r}")`.
        *   Returns `datetime.fromisoformat(text)` unconverted: aware datetimes preserve their timezone offset, and naive datetimes remain naive.
    *   **Argument Parsing `parse_arguments(argv: list[str] | None = None) -> argparse.Namespace`:**
        *   Constructs an `argparse.ArgumentParser` and returns `parser.parse_args(argv)`.
        *   Parser attributes: `prog="todo"`, `description="A small to-do list."`.
        *   Global option: `--db` defined before subcommands, with `default=DEFAULT_DB`, `metavar="PATH"`, and `help="SQLite database file (default: todo.db in the current directory)"`.
        *   Subcommands created with `dest="command"`, `required=True`, `metavar="COMMAND"`:
            *   `add`: `help="add a task"`
                *   Positional argument: `title`, `help="task title"`
                *   Option: `--due`, `type=iso_datetime`, `metavar="DATETIME"`, `help="due time, ISO-8601 (times without a UTC offset are local time)"`
            *   `list`: `help="list tasks"`
                *   Option: `--overdue`, `action="store_true"`, `help="only tasks that are not done and past due"`
            *   `done`: `help="mark a task as done"`
                *   Positional argument: `id`, `type=int`
            *   `rm`: `help="remove a task"`
                *   Positional argument: `id`, `type=int`
    *   **Task Formatting `format_tasks(tasks: Sequence[Task]) -> str`:**
        *   When `tasks` is empty: returns exactly `"No tasks."`.
        *   When `tasks` is non-empty: returns a header line followed by one line per task in the order given, joined by `\n` without a trailing newline.
        *   Line structure: four cells separated by two spaces (`"  "`):
            1.  `ID`: Right-aligned to the width of the longest id string or the header `"ID"`, whichever is wider.
            2.  `S`: Exactly one character: `'x'` if `task.done` is `True`, `'!'` if `task.is_overdue()` is `True`, or `' '` (a space) otherwise.
            3.  `DUE`: `task.due_at` converted to local time and formatted as `"%Y-%m-%d %H:%M"`, or `"-"` if `due_at is None`. Left-aligned to the width of the longest due cell or the header `"DUE"`, whichever is wider.
            4.  `TITLE`: The task title as stored.
        *   Header layout: `"ID"`, `"S"`, `"DUE"`, and `"TITLE"` aligned according to the exact same column width rules.
    *   **Command Execution `async def run(args: argparse.Namespace) -> str`:**
        *   Opens a `TaskStore(args.db)` using `async with`.
        *   Commands execution:
            *   `add`: Adds task via `store.add(title=args.title, due_at=args.due)`. If `store.add` raises `pydantic.ValidationError`, catch and raise `CliError("title must not be empty")`. On success, returns `f"Added task {task.id}: {task.title}"`.
            *   `list`: Returns `format_tasks(await store.list(overdue=args.overdue))`.
            *   `done`: Checks if `args.id` is outside SQLite's signed 64-bit integer range (`-2**63` to `2**63 - 1`). If outside range, immediately raises `CliError(f"no task with id {args.id}")` without calling the store. Otherwise calls `await store.mark_done(args.id)`. If result is `None`, raises `CliError(f"no task with id {args.id}")`. On success, returns `f"Completed task {task.id}: {task.title}"`.
            *   `rm`: Checks if `args.id` is outside SQLite's signed 64-bit integer range (`-2**63` to `2**63 - 1`). If outside range, immediately raises `CliError(f"no task with id {args.id}")` without calling the store. Otherwise calls `await store.remove(args.id)`. If result is `False`, raises `CliError(f"no task with id {args.id}")`. On success, returns `f"Removed task {args.id}"`.
    *   **Main Entry Point `main(argv: list[str] | None = None) -> int`:**
        *   Synchronous function. Calls `parse_arguments(argv)`.
        *   Invokes `output = asyncio.run(run(args))` inside a `try` block that catches only:
            *   `CliError as exc`: prints `f"todo: error: {exc}"` to `sys.stderr` and returns `1`.
            *   `sqlite3.Error as exc`: prints `f"todo: error: cannot use database {args.db!r}: {exc}"` to `sys.stderr` and returns `1`.
        *   Outside that `try` block, executes `print(output, flush=True)` and returns `0`.
        *   Handles `BrokenPipeError` raised from `print`: redirects standard output to null device via `os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())`, prints nothing to `sys.stderr`, and returns `1`.
        *   **Binary Prohibitions (Exceptions & Exits):**
            *   Do NOT catch `SystemExit` from `parse_arguments`. Invalid command lines exit `2` directly through `argparse`.
            *   Do NOT catch any other exceptions. Any exception from `run` other than `CliError` and `sqlite3.Error` (e.g., `KeyError`, `PermissionError`), and any exception from `print` other than `BrokenPipeError` (e.g., `OSError` with `errno.ENOSPC`), must propagate uncaught out of `main`.
            *   Do NOT print a traceback for runtime errors of the exit table (`CliError`, `sqlite3.Error`). Each must emit exactly one single line: `todo: error: …`.

---

### Specification: CLI Test Suite
**Target File(s):** `tests/test_cli.py`

*   **Requirements:**
    *   All tests invoke commands through `main([...])` against a database under `tmp_path` unless testing default path behavior or subprocess invocation.
    *   Tests requiring timezone manipulation must use the fixed zone fixture pattern:
        ```python
        @pytest.fixture
        def fixed_zone(monkeypatch):
            monkeypatch.setenv("TZ", "Etc/GMT-2")
            time.tzset()
            yield
            monkeypatch.undo()
            time.tzset()
        ```
    *   Implements Contract §7.1 test requirements #17 through #34 at full arity without omissions or alterations.

---

**Acceptance Criteria:**
1.  **Invalid ISO-8601 due date (#17):** `main(["--db", db, "add", "x", "--due", "next tuesday"])` raises `SystemExit` with code `2`, and standard error ends with `invalid ISO-8601 datetime: 'next tuesday' (example: 2030-01-31T17:00 or 2030-01-31T17:00:00+02:00)\n`.
2.  **Missing task id error (#18):** `done 7` and `rm 7` on an empty database each return `1` with standard error exactly `todo: error: no task with id 7\n`; and `CliError` is a subclass of `Exception`.
3.  **Empty or whitespace title (#19):** `add ""` and `add "   "` each return `1` with standard error exactly `todo: error: title must not be empty\n`, and `list` afterwards prints exactly `No tasks.`.
4.  **Inaccessible database (#20):** `--db <tmp_path>/nope/x.db list` (a directory that does not exist) returns `1`; standard error is one line ending in `\n`, which starts with `f"todo: error: cannot use database {path!r}: "`, where `path` is the string given to `--db`, and holds no `Traceback`.
5.  **Standard task lifecycle output (#21):** `add "write tests"` prints `Added task 1: write tests`; `done 1` prints `Completed task 1: write tests`; `list` then shows `x` in the `S` cell; `rm 1` prints `Removed task 1`; `list` then prints exactly `No tasks.`; each returns `0`.
6.  **Table formatting in UTC (#22):** In the zone `UTC` (set as §5.3 sets the fixed zone), after `add "Write report" --due 2030-01-31T17:00` and `add "Buy milk"`, `main(["--db", db, "list"])` returns `0` and prints exactly:
    ```text
    ID  S  DUE               TITLE
     1     2030-01-31 17:00  Write report
     2     -                 Buy milk
    ```
    and a newline.
7.  **Table formatting in fixed zone (#23):** In the fixed zone (`Etc/GMT-2`), `list` over one task due `2030-01-31T17:00:00Z` shows `2030-01-31 19:00` in its `DUE` cell.
8.  **List overdue filtering and status indicators (#24):** Over a past-due task, a future task, a past-due done task, and an undated task: `list --overdue` prints only the past-due task's title; `list` shows `!` in the past-due task's `S` cell, `x` in the done task's, and a space in the future and undated tasks'.
9.  **Format tasks column width calculation (#25):** `format_tasks` over two undated tasks with ids `7` and `100` and titles `a` and `b` returns exactly `" ID  S  DUE  TITLE\n  7     -    a\n100     -    b"`.
10. **Valid due time formats & direct helper verification (#26):** In the fixed zone, `--due` accepts `2030-01-01T10:00:00+02:00`, `2030-01-01T10:00:00Z`, `2030-01-01`, `9999-12-30T23:59:59Z`, `9999-12-30T23:59:59.999999Z`, and `1000-01-02T00:00:00Z`, each returning `0`, and `list` then returns `0`. Called directly, `iso_datetime("2030-01-01T12:00:00+02:00")` returns a value whose `utcoffset()` is `timedelta(hours=2)`, and `iso_datetime("2030-01-01T12:00")` returns a naive value.
11. **Required command argument validation (#27):** After `monkeypatch.chdir(tmp_path)`, `main([])` raises `SystemExit` with code `2`, and standard error contains `the following arguments are required: COMMAND`.
12. **Default database file creation (#28):** After `monkeypatch.chdir(tmp_path)`, `main(["add", "here"])` returns `0` and creates `tmp_path / "todo.db"`.
13. **Subprocess execution via module (#29):** `python -m todo --db <tmp_path file> add hi`, run as a subprocess of `sys.executable` with `cwd=tmp_path` and `timeout=10`, exits `0` with `Added task 1: hi` on standard output.
14. **Exception propagation discipline (#30):** With `TaskStore.list` patched to raise each of `KeyError("k")`, `PermissionError(errno.EACCES, "denied")`, and `BrokenPipeError(errno.EPIPE, "pipe")`, `main(["--db", db, "list"])` raises that same exception. With `sys.stdout` replaced by an object whose `write` raises `OSError(errno.ENOSPC, "No space left on device")` and whose `fileno()` returns the descriptor of an open file under `tmp_path`, `main(["--db", db, "list"])` raises an `OSError` whose `errno` is `errno.ENOSPC`.
15. **Help output fidelity (#31):** With `COLUMNS=200` in the environment: `parse_arguments(["--help"])` raises `SystemExit` with code `0`, and its standard output contains `usage: todo `, `--db PATH`, `A small to-do list.`, the `--db` help, and the four subcommand helps of §4.4; `parse_arguments(["add", "--help"])` output contains `--due DATETIME`, `task title`, and the `--due` help; `parse_arguments(["list", "--help"])` output contains the `--overdue` help.
16. **Large task id handling (#32):** On an empty database, `done 99999999999999999999`, `rm 9223372036854775808`, and `rm -9223372036854775809` each return `1` with standard error exactly `todo: error: no task with id <the id as given>\n`, and no `Traceback`; `done 9223372036854775807` returns `1` with the same line for its id.
17. **Due time boundary rejection (#33):** In the fixed zone, for `value` each of `0001-01-01T00:30`, `9999-12-31T23:30:00-01:00`, `9999-12-31T00:00:00Z`, `1000-01-01T23:59:59Z`, `1000-01-01T23:59:59.999999Z`, and `1000-01-02T01:00`, `main(["--db", db, "add", "x", "--due", value])` raises `SystemExit` with code `2`, standard error contains `f"due time out of range: {value!r}"` and not `title must not be empty`, and `list` afterwards prints exactly `No tasks.`.
18. **Broken pipe handling (#34):** `python -m todo --db <tmp_path file> list`, run as a subprocess of `sys.executable` with `cwd=tmp_path`, `timeout=10`, and standard output the write end of an `os.pipe()` whose read end was closed before the run, exits `1` with empty standard error.

**Verification:**
*   **Goal:** Verify all CLI commands, argument parsing configurations, formatting edge cases, subprocess entries, and error exit statuses across `src/todo/cli.py` and `src/todo/__main__.py`.
*   **Success Criteria:**
    *   All 18 automated tests in `tests/test_cli.py` pass cleanly.
    *   All tests in `tests/test_models.py` and `tests/test_storage.py` continue to pass without regressions.
    *   Running the test suite creates no `todo.db` in the repository root directory.
    *   The package directory `src/todo/` contains exactly the five permitted files: `__init__.py`, `__main__.py`, `cli.py`, `models.py`, and `storage.py`.

## Carried from the directive

The text below is the directive's own, copied verbatim. Where it and the specification above differ, the text below governs. Each numbered case below is a test of every clause it states; a line above that names a case by number points to it and does not restate it.

2. **M2 - Command-Line Interface (Covers Contract §4.4 + §4.5).**
   `src/todo/cli.py` (`DEFAULT_DB`, `CliError`, `iso_datetime`, `parse_arguments`,
   `format_tasks`, `run`, `main`) and `src/todo/__main__.py`. Tests: `tests/test_cli.py`, holding
   Contract §7.1 #17–#34.
   *Must-carry:* `class CliError(Exception)`. REQUIRED test, by property: `CliError` is a subclass
   of `Exception`.
   *Must-carry:* `src/todo/__main__.py` is exactly five lines: `import sys`, an empty line,
   `from .cli import main`, an empty line, and `sys.exit(main())`.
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
