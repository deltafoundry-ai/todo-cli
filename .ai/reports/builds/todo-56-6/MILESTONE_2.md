### Milestone 2: Command-Line Interface (Covers Contract §4.4 + §4.5)

**Objective:**
Implement the command-line interface and package entry points for `todo`, providing commands to add, list, complete, and remove tasks with formatted output and resilient error handling.

**Strategic Context:**
*   **Current State:** M1 delivered the core package setup (`pyproject.toml`, `src/todo/__init__.py`), the task domain model and datetime normalization (`src/todo/models.py`), and the asynchronous SQLite storage engine (`src/todo/storage.py`) verified by `tests/test_models.py` and `tests/test_storage.py`.
*   **Target State:** Complete the application by implementing `src/todo/cli.py` and `src/todo/__main__.py`, verified by `tests/test_cli.py` covering acceptance criteria #17–#34. The package must contain exactly `__init__.py`, `__main__.py`, `cli.py`, `models.py`, and `storage.py`.

---

### Specification: Command-Line Interface (`cli.py`)
**Target File(s):** `src/todo/cli.py`

*   **Constants and Helpers:**
    *   `DEFAULT_DB = "todo.db"` (a path relative to the current directory).
    *   `class CliError(Exception)` — represents a user-facing runtime error.
    *   `iso_datetime(text: str) -> datetime`:
        *   Parses text with `datetime.fromisoformat(text)`.
        *   On `ValueError`, raises `argparse.ArgumentTypeError(f"invalid ISO-8601 datetime: {text!r} (example: 2030-01-31T17:00 or 2030-01-31T17:00:00+02:00)")`.
        *   When the parsed datetime cannot be converted by `ensure_utc` (raising `ValueError` or `OverflowError`, e.g. times falling before year 1 or after year 9999 in UTC), raises `argparse.ArgumentTypeError(f"due time out of range: {text!r}")`.
*   **Argument Parsing:**
    *   Signature: `parse_arguments(argv: list[str] | None = None) -> argparse.Namespace`.
    *   Constructs parser with `prog="todo"`, `description="A small to-do list."`.
    *   Global option `--db`, `default=DEFAULT_DB`, `metavar="PATH"`, `help="SQLite database file (default: todo.db in the current directory)"`, specified before the subcommand.
    *   Subcommands configured with `dest="command"`, `required=True`, `metavar="COMMAND"`:

        | command | help | arguments |
        |---|---|---|
        | `add` | `add a task` | positional `title` (help `task title`); `--due`, `type=iso_datetime`, `metavar="DATETIME"`, help `due time, ISO-8601 (times without a UTC offset are local time)` |
        | `list` | `list tasks` | `--overdue`, `action="store_true"`, help `only tasks that are not done and past due` |
        | `done` | `mark a task as done` | positional `id`, `type=int` |
        | `rm` | `remove a task` | positional `id`, `type=int` |

    *   Returns `parser.parse_args(argv)`.
*   **Table Formatting:**
    *   Signature: `format_tasks(tasks: Sequence[Task]) -> str`.
    *   When `tasks` is empty, returns exactly `No tasks.`.
    *   Otherwise, returns a header line followed by one line per task in the order given, joined by `\n` without a trailing newline.
    *   Each row consists of four cells separated by exactly two spaces (`  `):
        1.  `ID` — right-aligned to the width of the longest id or of `ID`, whichever is wider.
        2.  `S` — single character: `x` for a done task, `!` for an overdue task (`Task.is_overdue()`), or a space otherwise.
        3.  `DUE` — `due_at` formatted in local time as `%Y-%m-%d %H:%M`, or `-` when `None`, left-aligned to the width of the longest such cell or of `DUE`, whichever is wider.
        4.  `TITLE` — the title as stored.
    *   Header line uses `ID`, `S`, `DUE`, and `TITLE` aligned by the exact same width rules.
    *   Example rendering (local time zone `UTC`; task 1 due `2030-01-31T17:00`, not done; task 2 with no due time, not done):
        ```text
        ID  S  DUE               TITLE
         1     2030-01-31 17:00  Write report
         2     -                 Buy milk
        ```
*   **Command Execution:**
    *   Signature: `async def run(args: argparse.Namespace) -> str`.
    *   Opens `TaskStore(args.db)` via `async with`, executes the requested command, and returns output text:

        | command | output | error |
        |---|---|---|
        | `add` | `Added task {id}: {title}` | a `ValidationError` from the store becomes `CliError("title must not be empty")` |
        | `list` | `format_tasks(await store.list(overdue=args.overdue))` | — |
        | `done` | `Completed task {id}: {title}` | no such id: `CliError(f"no task with id {id}")` |
        | `rm` | `Removed task {id}` | no such id: `CliError(f"no task with id {id}")` |

    *   Integer overflow guard: for `done` and `rm`, if `args.id` is outside SQLite's signed 64-bit integer range (`-2**63` to `2**63 - 1`), `run` raises `CliError(f"no task with id {args.id}")` immediately without querying the store.
*   **Entry Point Execution and Error Handling:**
    *   Signature: `main(argv: list[str] | None = None) -> int`.
    *   Synchronous. Calls `parse_arguments(argv)`, then runs `output = asyncio.run(run(args))` inside a `try` block catching:
        *   `CliError`: prints `todo: error: {exc}` to `sys.stderr` and returns `1`.
        *   `sqlite3.Error`: prints `todo: error: cannot use database {args.db!r}: {exc}` to `sys.stderr` and returns `1`.
    *   Outside the `try` block, executes `print(output, flush=True)` and returns `0`.
    *   When `print` raises `BrokenPipeError` (standard output reader closed), catches it, points standard output at the null device using `os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())`, prints nothing to standard error, and returns `1`.
*   **Binary Prohibitions & Architectural Rules:**
    *   `main` must NOT catch argparse's `SystemExit`: invalid command-line inputs must exit code `2` through argparse.
    *   `main` must NOT catch any exceptions other than `CliError`, `sqlite3.Error`, and `BrokenPipeError` (on output print). Any unexpected exception (e.g. `KeyError` from a mock) must propagate uncaught.
    *   A blank title of whitespace only must be rejected with `todo: error: title must not be empty` and exit `1`.
    *   A runtime error that `main` catches (`CliError`, `sqlite3.Error`) must never emit a Python traceback; each emits a single line starting with `todo: error: `. Every other exception propagates out of `main`.
    *   A closed standard output must end quietly with exit status `1` and no output on standard error.
    *   Due times out of range must be reported as due time errors (`due time out of range`), not title errors.
    *   The package layout must remain restricted: `src/todo/` holds exactly `__init__.py`, `__main__.py`, `cli.py`, `models.py`, and `storage.py`.

---

### Specification: Entry Point (`__main__.py`)
**Target File(s):** `src/todo/__main__.py`

*   **Requirements:**
    *   Provides execution capability via `python -m todo`.
    *   Content must be exactly:
        ```python
        import sys

        from .cli import main

        sys.exit(main())
        ```

---

### Specification: CLI Test Suite (`test_cli.py`)
**Target File(s):** `tests/test_cli.py`

*   **Requirements:**
    *   Database isolation: tests must open databases either as `":memory:"` or under `tmp_path`. When testing default database behavior, tests must run `monkeypatch.chdir(tmp_path)` so that running the suite never leaves `todo.db` in the repository root.
    *   Time zone isolation: tests asserting local time formatting or conversions fix the zone with this fixture, in `Etc/GMT-2` (the fixed zone), or in `UTC` where a test says so (#22):
        ```python
        @pytest.fixture
        def fixed_zone(monkeypatch):
            monkeypatch.setenv("TZ", "Etc/GMT-2")
            time.tzset()
            yield
            monkeypatch.undo()
            time.tzset()
        ```

---

**Acceptance Criteria:**

17. `main(["--db", db, "add", "x", "--due", "next tuesday"])` raises `SystemExit` with code `2`, and standard error ends with `invalid ISO-8601 datetime: 'next tuesday' (example: 2030-01-31T17:00 or 2030-01-31T17:00:00+02:00)\n`.
18. `done 7` and `rm 7` on an empty database each return `1` with standard error exactly `todo: error: no task with id 7\n`.
19. `add ""` and `add "   "` each return `1` with standard error exactly `todo: error: title must not be empty\n`, and `list` afterwards prints exactly `No tasks.`
20. `--db <tmp_path>/nope/x.db list` (a directory that does not exist) returns `1`; standard error starts with `f"todo: error: cannot use database {path!r}: "`, where `path` is the string given to `--db`, and holds no `Traceback`.
21. `add "write tests"` prints `Added task 1: write tests`; `done 1` prints `Completed task 1: write tests`; `list` then shows `x` in the `S` cell; `rm 1` prints `Removed task 1`; `list` then prints exactly `No tasks.`; each returns `0`.
22. In the zone `UTC` (set as §5.3 sets the fixed zone), the two tasks of §4.4's example produce exactly that table.
23. In the fixed zone, `list` over one task due `2030-01-31T17:00:00Z` shows `2030-01-31 19:00` in its `DUE` cell.
24. Over a past-due task, a future task, a past-due done task and an undated task: `list --overdue` prints only the past-due task's title; `list` shows `!` in the past-due task's `S` cell, `x` in the done task's, and a space in the future and undated tasks'.
25. `format_tasks` over two undated tasks with ids `7` and `100` and titles `a` and `b` returns exactly `" ID  S  DUE  TITLE\n  7     -    a\n100     -    b"`.
26. `--due` accepts `2030-01-01T10:00:00+02:00`, `2030-01-01T10:00:00Z` and `2030-01-01`, each returning `0`.
27. After `monkeypatch.chdir(tmp_path)`, `main([])` raises `SystemExit` with code `2`, and standard error contains `the following arguments are required: COMMAND`.
28. After `monkeypatch.chdir(tmp_path)`, `main(["add", "here"])` returns `0` and creates `tmp_path / "todo.db"`.
29. `python -m todo --db <tmp_path file> add hi`, run as a subprocess of `sys.executable` with `cwd=tmp_path` and `timeout=10`, exits `0` with `Added task 1: hi` on standard output.
30. With `TaskStore.list` patched to raise each of `KeyError("k")`, `PermissionError(errno.EACCES, "denied")` and `BrokenPipeError(errno.EPIPE, "pipe")`, `main(["--db", db, "list"])` raises that same exception. With `sys.stdout` replaced by an object whose `write` raises `OSError(errno.ENOSPC, "No space left on device")` and whose `fileno()` returns the descriptor of an open file under `tmp_path`, `main(["--db", db, "list"])` raises an `OSError` whose `errno` is `errno.ENOSPC`.
31. With `COLUMNS=200` in the environment, `parse_arguments(["--help"])` raises `SystemExit` with code `0`, and its standard output contains `usage: todo `, `--db PATH`, `A small to-do list.`, the `--db` help and the four subcommand helps of §4.4; `parse_arguments(["add", "--help"])` output contains `--due DATETIME`, `task title` and the `--due` help; `parse_arguments(["list", "--help"])` output contains the `--overdue` help.
32. On an empty database, `done 99999999999999999999`, `rm 9223372036854775808` and `rm -9223372036854775809` each return `1` with standard error exactly `todo: error: no task with id <the id as given>\n`, and no `Traceback`; `done 9223372036854775807` returns `1` with the same line for its id.
33. In the fixed zone, for `value` each of `0001-01-01T00:30` and `9999-12-31T23:30:00-01:00`, `main(["--db", db, "add", "x", "--due", value])` raises `SystemExit` with code `2`, standard error contains `f"due time out of range: {value!r}"` and not `title must not be empty`, and `list` afterwards prints exactly `No tasks.`
34. `python -m todo --db <tmp_path file> list`, run as a subprocess of `sys.executable` with `cwd=tmp_path`, `timeout=10`, and standard output the write end of an `os.pipe()` whose read end was closed before the run, exits `1` with empty standard error.

**Verification:**
*   **Goal:** Verify all CLI parsing, formatting, execution, error trapping, exit statuses, and subprocess entry point behaviors against the contract specifications.
*   **Success Criteria:**
    *   `tests/test_cli.py` contains tests verifying all 18 cases (#17–#34) and passes completely.
    *   Running the test suite creates no `todo.db` in the repository root.
    *   Subprocess execution of `python -m todo` succeeds without timing out.
    *   The package directory `src/todo/` contains only the five specified files: `__init__.py`, `__main__.py`, `cli.py`, `models.py`, and `storage.py`.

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
   Asserted by prefix, since `{exc}` is SQLite's wording:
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
   asserted whole; and a due time `ensure_utc` cannot convert raises
   `argparse.ArgumentTypeError(f"due time out of range: {text!r}")`. REQUIRED test, by property: in
   `Etc/GMT-2`, `--due 0001-01-01T00:30`, whose conversion raises `ValueError`, and
   `--due 9999-12-31T23:30:00-01:00`, whose conversion raises `OverflowError`, each exit `2` with
   `due time out of range: '<the value>'` and add no task.
   *Must-carry:* tests that depend on the local zone fix it with M1's fixture form:
   `monkeypatch.setenv("TZ", …)`, `time.tzset()`, `yield`, `monkeypatch.undo()`, `time.tzset()`.
   *Must-carry:* the list table: cells joined by two spaces; `ID` right-aligned, `DUE`
   left-aligned, each to its widest cell or header; `S` is `x`, `!` or a space; `DUE` is local
   time as `%Y-%m-%d %H:%M` or `-`. REQUIRED test, by property: with the local time zone UTC, the
   two tasks of §4.4's example render exactly as its table. REQUIRED tests, by property: in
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
