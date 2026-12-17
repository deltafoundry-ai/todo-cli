### Milestone 2: Command-Line Interface

**Objective:**
Implement the user-facing command-line interface and package executable entry points in `src/todo/cli.py` and `src/todo/__main__.py`, verified by end-to-end and component tests in `tests/test_cli.py`.

**Strategic Context:**
*   **Current State:** M1 delivered the foundational package layout, the Pydantic data model `Task` with `ensure_utc` in `src/todo/models.py`, and the asynchronous SQLite persistence engine `TaskStore` in `src/todo/storage.py`.
*   **Target State:** The package provides a fully functional CLI supporting `add`, `list`, `done`, and `rm` subcommands with robust error handling, proper exit codes, ISO-8601 parsing with range validation, formatted tabular output in local time, and entry point execution via `todo` or `python -m todo`.

---

### Specification: Command-Line Interface (`cli.py`)
**Target File(s):** `src/todo/cli.py`

*   **Requirements:**
    *   **Constants & Exceptions:**
        *   Define `DEFAULT_DB = "todo.db"` (relative path to current working directory).
        *   Define `class CliError(Exception)` representing user-facing runtime errors.
    *   **Datetime Parsing (`iso_datetime`):**
        *   Signature: `iso_datetime(text: str) -> datetime`.
        *   Parses input using `datetime.fromisoformat(text)`.
        *   On `ValueError`, raise `argparse.ArgumentTypeError(f"invalid ISO-8601 datetime: {text!r} (example: 2030-01-31T17:00 or 2030-01-31T17:00:00+02:00)")`.
        *   Validate range using `ensure_utc` from `models.py`: if `ensure_utc` raises `ValueError` or `OverflowError`, or if the resulting UTC instant is before `1000-01-02T00:00:00+00:00` or not before `9999-12-31T00:00:00+00:00`, raise `argparse.ArgumentTypeError(f"due time out of range: {text!r}")`.
        *   Return the unconverted `datetime.fromisoformat(text)` value (retaining naive or offset-aware properties).
    *   **Argument Parsing (`parse_arguments`):**
        *   Signature: `parse_arguments(argv: list[str] | None = None) -> argparse.Namespace`.
        *   Construct an `argparse.ArgumentParser` with `prog="todo"` and `description="A small to-do list."`.
        *   Configure global option `--db` with `default=DEFAULT_DB`, `metavar="PATH"`, and help `SQLite database file (default: todo.db in the current directory)`. Placed before subcommands.
        *   Configure subcommands with `dest="command"`, `required=True`, and `metavar="COMMAND"`:
            *   `add`: help `add a task`; positional argument `title` (help `task title`); optional `--due`, `type=iso_datetime`, `metavar="DATETIME"`, help `due time, ISO-8601 (times without a UTC offset are local time)`.
            *   `list`: help `list tasks`; optional `--overdue`, `action="store_true"`, help `only tasks that are not done and past due`.
            *   `done`: help `mark a task as done`; positional argument `id`, `type=int`.
            *   `rm`: help `remove a task`; positional argument `id`, `type=int`.
        *   Return `parser.parse_args(argv)`.
    *   **Task Formatting (`format_tasks`):**
        *   Signature: `format_tasks(tasks: Sequence[Task]) -> str`.
        *   When `tasks` is empty, return exactly `No tasks.`.
        *   When `tasks` is non-empty, return a header followed by one line per task in the order given, joined by `\n` without trailing newline.
        *   Layout columns separated by exactly two spaces:
            1.  `ID`: right-aligned to the width of the longest id or of `ID`, whichever is wider.
            2.  `S`: 1 character — `x` if task is done; `!` if task is overdue (`Task.is_overdue()`); space ` ` otherwise.
            3.  `DUE`: formatted in local time as `%Y-%m-%d %H:%M`, or `-` if `due_at` is `None`, left-aligned to the width of the longest cell or `DUE`, whichever is wider.
            4.  `TITLE`: task title as stored.
        *   Header cells: `ID`, `S`, `DUE`, `TITLE` aligned to matching column widths.
    *   **Command Execution (`run`):**
        *   Signature: `async def run(args: argparse.Namespace) -> str`.
        *   Manage database connection via `async with TaskStore(args.db) as store:`.
        *   Handle `add`: invoke `store.add(title=args.title, due_at=args.due)`. If `pydantic.ValidationError` is raised, raise `CliError("title must not be empty")`. Return `f"Added task {task.id}: {task.title}"`.
        *   Handle `list`: invoke `await store.list(overdue=args.overdue)`, format with `format_tasks(tasks)`, and return the resulting text.
        *   Handle `done`: validate `id` fits within SQLite signed 64-bit integer range (`-2**63 <= args.id <= 2**63 - 1`); if outside range, raise `CliError(f"no task with id {args.id}")` without store access. Call `await store.mark_done(args.id)`. If result is `None`, raise `CliError(f"no task with id {args.id}")`. Return `f"Completed task {task.id}: {task.title}"`.
        *   Handle `rm`: validate `id` fits within SQLite signed 64-bit integer range (`-2**63 <= args.id <= 2**63 - 1`); if outside range, raise `CliError(f"no task with id {args.id}")` without store access. Call `await store.remove(args.id)`. If `False`, raise `CliError(f"no task with id {args.id}")`. Return `f"Removed task {args.id}"`.
    *   **CLI Entry Point (`main`):**
        *   Signature: `main(argv: list[str] | None = None) -> int`.
        *   Synchronously invoke `parse_arguments(argv)` and `asyncio.run(run(args))`.
        *   Catch only:
            *   `CliError`: write `f"todo: error: {exc}\n"` to `sys.stderr` and return `1`.
            *   `sqlite3.Error`: write `f"todo: error: cannot use database {args.db!r}: {exc}\n"` to `sys.stderr` and return `1`.
        *   Outside the try block handling `run`: call `print(output, flush=True)` and return `0`.
        *   If `BrokenPipeError` is raised from `print`: redirect stdout via `os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())`, print nothing to stderr, and return `1`.
        *   Binary Prohibitions:
            *   Do NOT catch `SystemExit`: invalid CLI arguments exit with code `2` via argparse directly.
            *   Do NOT catch any exception other than `CliError`, `sqlite3.Error`, and `BrokenPipeError`: all other exceptions must propagate unhandled.
            *   Do NOT print tracebacks for handled runtime errors.
*   **Architecture Notes:**
    *   `src/todo/` must strictly contain only `__init__.py`, `__main__.py`, `cli.py`, `models.py`, and `storage.py`. No additional modules or helpers may be created.

---

### Specification: Executable Module Entry Point (`__main__.py`)
**Target File(s):** `src/todo/__main__.py`

*   **Requirements:**
    *   Provide entry point execution for `python -m todo`.
    *   Import `sys` and `from .cli import main`.
    *   Invoke `sys.exit(main())` at module top-level.

---

**Acceptance Criteria:**
1.  `main(["--db", db, "add", "x", "--due", "next tuesday"])` raises `SystemExit` with code `2`, and standard error ends with `invalid ISO-8601 datetime: 'next tuesday' (example: 2030-01-31T17:00 or 2030-01-31T17:00:00+02:00)\n`.
2.  `done 7` and `rm 7` on an empty database each return `1` with standard error exactly `todo: error: no task with id 7\n`; and `CliError` is a subclass of `Exception`.
3.  `add ""` and `add "   "` each return `1` with standard error exactly `todo: error: title must not be empty\n`, and `list` afterwards prints exactly `No tasks.`
4.  `--db <tmp_path>/nope/x.db list` (a directory that does not exist) returns `1`; standard error is one line ending in `\n`, which starts with `f"todo: error: cannot use database {path!r}: "`, where `path` is the string given to `--db`, and holds no `Traceback`.
5.  `add "write tests"` prints `Added task 1: write tests`; `done 1` prints `Completed task 1: write tests`; `list` then shows `x` in the `S` cell; `rm 1` prints `Removed task 1`; `list` then prints exactly `No tasks.`; each returns `0`.
6.  In the zone `UTC` (set via §5.3 fixture), after `add "Write report" --due 2030-01-31T17:00` and `add "Buy milk"`, `main(["--db", db, "list"])` returns `0` and prints exactly the Contract §4.4 example table and a newline.
7.  In the fixed zone (`Etc/GMT-2`), `list` over one task due `2030-01-31T17:00:00Z` shows `2030-01-31 19:00` in its `DUE` cell.
8.  Over a past-due task, a future task, a past-due done task and an undated task: `list --overdue` prints only the past-due task's title; `list` shows `!` in the past-due task's `S` cell, `x` in the done task's, and a space in the future and undated tasks'.
9.  `format_tasks` over two undated tasks with ids `7` and `100` and titles `a` and `b` returns exactly `" ID  S  DUE  TITLE\n  7     -    a\n100     -    b"`.
10. In the fixed zone, `--due` accepts `2030-01-01T10:00:00+02:00`, `2030-01-01T10:00:00Z`, `2030-01-01`, `9999-12-30T23:59:59Z`, `9999-12-30T23:59:59.999999Z` and `1000-01-02T00:00:00Z`, each returning `0`, and `list` then returns `0`. Called directly, `iso_datetime("2030-01-01T12:00:00+02:00")` returns a value whose `utcoffset()` is `timedelta(hours=2)`, and `iso_datetime("2030-01-01T12:00")` returns a naive value.
11. After `monkeypatch.chdir(tmp_path)`, `main([])` raises `SystemExit` with code `2`, and standard error contains `the following arguments are required: COMMAND`.
12. After `monkeypatch.chdir(tmp_path)`, `main(["add", "here"])` returns `0` and creates `tmp_path / "todo.db"`.
13. `python -m todo --db <tmp_path file> add hi`, run as a subprocess of `sys.executable` with `cwd=tmp_path` and `timeout=10`, exits `0` with `Added task 1: hi` on standard output.
14. With `TaskStore.list` patched to raise each of `KeyError("k")`, `PermissionError(errno.EACCES, "denied")` and `BrokenPipeError(errno.EPIPE, "pipe")`, `main(["--db", db, "list"])` raises that same exception. With `sys.stdout` replaced by an object whose `write` raises `OSError(errno.ENOSPC, "No space left on device")` and whose `fileno()` returns the descriptor of an open file under `tmp_path`, `main(["--db", db, "list"])` raises an `OSError` whose `errno` is `errno.ENOSPC`.
15. With `COLUMNS=200` in the environment, `parse_arguments(["--help"])` raises `SystemExit` with code `0`, and its standard output contains `usage: todo `, `--db PATH`, `A small to-do list.`, the `--db` help and the four subcommand helps of §4.4; `parse_arguments(["add", "--help"])` output contains `--due DATETIME`, `task title` and the `--due` help; `parse_arguments(["list", "--help"])` output contains the `--overdue` help.
16. On an empty database, `done 99999999999999999999`, `rm 9223372036854775808` and `rm -9223372036854775809` each return `1` with standard error exactly `todo: error: no task with id <the id as given>\n`, and no `Traceback`; `done 9223372036854775807` returns `1` with the same line for its id.
17. In the fixed zone, for `value` each of `0001-01-01T00:30`, `9999-12-31T23:30:00-01:00`, `9999-12-31T00:00:00Z`, `1000-01-01T23:59:59Z`, `1000-01-01T23:59:59.999999Z` and `1000-01-02T01:00`, `main(["--db", db, "add", "x", "--due", value])` raises `SystemExit` with code `2`, standard error contains `f"due time out of range: {value!r}"` and not `title must not be empty`, and `list` afterwards prints exactly `No tasks.`
18. `python -m todo --db <tmp_path file> list`, run as a subprocess of `sys.executable` with `cwd=tmp_path`, `timeout=10`, and standard output the write end of an `os.pipe()` whose read end was closed before the run, exits `1` with empty standard error.

**Verification:**
*   **Goal:** Verify all CLI commands, argument parsers, formatting tables, exception handling paths, and process entry points satisfy Contract §7.1 items #17 through #34.
*   **Success Criteria:**
    *   Test suite `tests/test_cli.py` executes and passes with zero failures.
    *   Tests verify carried items #17 through #34 index-by-index:
        *   Carried #17: Invalid ISO datetime format rejection and stderr text.
        *   Carried #18: Missing task id handling for `done` and `rm`, and `CliError` inheritance.
        *   Carried #19: Whitespace and empty title rejection and database cleanliness.
        *   Carried #20: Database connection failure single-line error format without traceback.
        *   Carried #21: Happy-path lifecycle (`add`, `done`, `list`, `rm`) output messages.
        *   Carried #22: Table rendering in `UTC` matching §4.4 specification.
        *   Carried #23: Local time zone conversion in `Etc/GMT-2`.
        *   Carried #24: Status indicators (`!`, `x`, space) and `--overdue` filtering.
        *   Carried #25: Right-aligned IDs and column alignment with variable-width IDs.
        *   Carried #26: Valid `--due` boundary values acceptance and direct `iso_datetime` returns.
        *   Carried #27: Missing subcommand argument error handling.
        *   Carried #28: Default `todo.db` creation in current working directory.
        *   Carried #29: Subprocess execution via `python -m todo`.
        *   Carried #30: Uncaught exception propagation for non-CLI runtime errors and `ENOSPC`.
        *   Carried #31: Full help output matching §4.4 help strings under `COLUMNS=200`.
        *   Carried #32: 64-bit integer overflow/underflow id bounds rejection.
        *   Carried #33: Due time out of range rejection for boundary values.
        *   Carried #34: `BrokenPipeError` silent termination with code `1`.
    *   No regression in M1 tests: `tests/test_models.py` and `tests/test_storage.py` continue to pass.

## Carried from the directive

The text below is the directive's own, copied verbatim. Where it and the specification above differ, the text below governs. Each numbered case below is a test of every clause it states; a line above that names a case by number points to it and does not restate it.

2. **M2 - Command-Line Interface (Covers Contract §4.4 + §4.5).**
   `src/todo/cli.py` (`DEFAULT_DB`, `CliError`, `iso_datetime`, `parse_arguments`,
   `format_tasks`, `run`, `main`) and `src/todo/__main__.py`. Tests: `tests/test_cli.py`, holding
   Contract §7.1 #17–#34.
   *Must-carry:* `class CliError(Exception)`. REQUIRED test, by property: `CliError` is a subclass
   of `Exception`.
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
