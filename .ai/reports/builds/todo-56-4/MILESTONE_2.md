### Milestone 2: Command-Line Interface

**Objective:**
Implement the user-facing command-line interface and entry points for `todo`, providing commands to add, list, complete, and remove tasks with robust ISO-8601 datetime parsing, formatted tabular display, error handling without tracebacks, and complete test verification.

**Strategic Context:**
*   **Current State:** Milestone 1 established the package foundation, Pydantic task model (`Task`), UTC helper (`ensure_utc`), and asynchronous SQLite persistence layer (`TaskStore`).
*   **Target State:** Complete, installable CLI application providing the `todo` command and `python -m todo` executable module backed by `TaskStore`, verified against Contract §7.1 items #14–#24.

---

### Specification: Command-Line Interface Helper & Parser
**Target File(s):** `src/todo/cli.py`

*   **Constants and Helpers:**
    *   `DEFAULT_DB = "todo.db"`: A relative path string pointing to `todo.db` in the current working directory.
    *   `class CliError(Exception)`: User-facing runtime exception.
    *   `iso_datetime(text: str) -> datetime`: Parses `text` via `datetime.fromisoformat(text)`. If a `ValueError` occurs, raises `argparse.ArgumentTypeError(f"invalid ISO-8601 datetime: {text!r} (example: 2030-01-31T17:00 or 2030-01-31T17:00:00+02:00)")`.
*   **Argument Parser Construction (`parse_arguments`):**
    *   Signature: `parse_arguments(argv: list[str] | None = None) -> argparse.Namespace`
    *   Returns `parser.parse_args(argv)`.
    *   Parser configuration:
        *   `prog="todo"`
        *   `description="A small to-do list."`
    *   Global options (must precede the subcommand on the command line):
        *   `--db`: `default=DEFAULT_DB`, `metavar="PATH"`, `help="SQLite database file (default: todo.db in the current directory)"`.
    *   Subcommands configuration:
        *   `dest="command"`, `required=True`, `metavar="COMMAND"`.
    *   Subcommands table:

| command | help | arguments |
|---|---|---|
| `add` | `add a task` | positional `title` (help `task title`); `--due`, `type=iso_datetime`, `metavar="DATETIME"`, help `due time, ISO-8601 (times without a UTC offset are local time)` |
| `list` | `list tasks` | `--overdue`, `action="store_true"`, help `only tasks that are not done and past due` |
| `done` | `mark a task as done` | positional `id`, `type=int` |
| `rm` | `remove a task` | positional `id`, `type=int` |

---

### Specification: Output Formatter
**Target File(s):** `src/todo/cli.py`

*   **Table Rendering (`format_tasks`):**
    *   Signature: `format_tasks(tasks: Sequence[Task]) -> str`
    *   When `tasks` is empty: returns exactly `No tasks.`
    *   When `tasks` is non-empty:
        *   Returns a header line followed by one line per task in the order given, joined by `\n` with no trailing newline.
        *   Each line comprises four cells separated by two spaces:
            1.  `ID`: Task id right-aligned to the width of the longest id or the width of `ID`, whichever is wider.
            2.  `S`: Single character:
                *   `x` if task is done (`task.done is True`).
                *   `!` if task is overdue (`Task.is_overdue()`).
                *   A space (` `) otherwise.
            3.  `DUE`: `due_at` formatted in local time as `%Y-%m-%d %H:%M`, or `-` when `due_at is None`. Left-aligned to the width of the longest such cell or the width of `DUE`, whichever is wider.
            4.  `TITLE`: The task title as stored.
        *   The header line consists of `ID`, `S`, `DUE`, and `TITLE` aligned according to the exact same cell width rules.
    *   Reference Rendering Example:
        With local time zone UTC, tasks `1` (`Write report`, due `2030-01-31T17:00`, not done) and `2` (`Buy milk`, no due time, not done) format exactly as:
```text
ID  S  DUE               TITLE
 1     2030-01-31 17:00  Write report
 2     -                 Buy milk
```

---

### Specification: Async Execution & Synchronous Entry Point
**Target File(s):** `src/todo/cli.py`

*   **Async Command Runner (`run`):**
    *   Signature: `async def run(args: argparse.Namespace) -> str`
    *   Opens a `TaskStore(args.db)` using `async with`, executes the parsed command, and returns the output string:

| command | output | error |
|---|---|---|
| `add` | `Added task {id}: {title}` | a `ValidationError` from the store becomes `CliError("title must not be empty")` |
| `list` | `format_tasks(await store.list(overdue=args.overdue))` | — |
| `done` | `Completed task {id}: {title}` | no such id: `CliError(f"no task with id {id}")` |
| `rm` | `Removed task {id}` | no such id: `CliError(f"no task with id {id}")` |

*   **Synchronous Entry Point (`main`):**
    *   Signature: `main(argv: list[str] | None = None) -> int`
    *   Executes:
        1.  `args = parse_arguments(argv)`
        2.  `print(asyncio.run(run(args)))`
        3.  returns `0` on success.
    *   Exception handling:
        *   Catch `CliError`: print `todo: error: {exc}` to `sys.stderr` and return `1`.
        *   Catch `(sqlite3.Error, OSError)`: print `todo: error: cannot use database {args.db!r}: {exc}` to `sys.stderr` and return `1`.
    *   Binary Prohibitions & Anti-Patterns:
        *   `main` MUST NOT catch `SystemExit`. An invalid command line causes argparse to print usage/error to standard error and raise `SystemExit(2)`, which must propagate uncaught.
        *   `main` MUST NOT catch any other exception types.
        *   Runtime errors MUST NOT emit Python tracebacks; each error must be emitted as a single `todo: error: …` line to standard error.
    *   Exit status summary:
        *   `0`: Success.
        *   `1`: Unknown task id, title empty after stripping whitespace, or unusable database file.
        *   `2`: Invalid command line (handled by argparse).
    *   Execution footer:
        *   `cli.py` ends with: `if __name__ == "__main__": sys.exit(main())`

---

### Specification: Executable Module Entry Point
**Target File(s):** `src/todo/__main__.py`

*   Provides the executable entry point when running `python -m todo`.
*   Contents must be exactly:
```python
import sys

from .cli import main

sys.exit(main())
```

---

### Specification: Automated CLI Test Suite
**Target File(s):** `tests/test_cli.py`

*   Implements automated verification for Contract §7.1 items #14 through #24.
*   Database test isolation:
    *   Tests run through `main([...])` on a database file located under pytest's `tmp_path` fixture unless testing the default database.
    *   Default database test MUST use `monkeypatch.chdir(tmp_path)` before calling `main(["add", "here"])` to guarantee no `todo.db` is left in the project root or invocation directory.

---

**Acceptance Criteria:**
1.  `main(["--db", db, "add", "x", "--due", "next tuesday"])` raises `SystemExit` with code `2`, and standard error contains `invalid ISO-8601 datetime: 'next tuesday'`.
2.  `done 7` and `rm 7` on an empty database each return `1` with standard error exactly `todo: error: no task with id 7\n`.
3.  `add ""` and `add "   "` each return `1` with standard error exactly `todo: error: title must not be empty\n`, and `list` afterwards prints exactly `No tasks.`
4.  `--db <tmp_path>/nope/x.db list` (a directory that does not exist) returns `1`; standard error starts with `todo: error: cannot use database ` and holds no `Traceback`.
5.  `add "write tests"` prints `Added task 1: write tests`; `done 1` prints `Completed task 1: write tests`; `list` then shows `x` in the `S` cell; `rm 1` prints `Removed task 1`; `list` then prints exactly `No tasks.`; each returns `0`.
6.  With the local time zone UTC (`monkeypatch.setenv("TZ", "UTC")` and `time.tzset()`), the two tasks of §4.4's example produce exactly that table.
7.  `list --overdue` over a past-due task, a future task, a past-due done task and an undated task prints only the past-due task's title.
8.  `--due` accepts `2030-01-01T10:00:00+02:00`, `2030-01-01T10:00:00Z` and `2030-01-01`, each returning `0`.
9.  `main([])` raises `SystemExit` with code `2`.
10. After `monkeypatch.chdir(tmp_path)`, `main(["add", "here"])` returns `0` and creates `tmp_path / "todo.db"`.
11. `python -m todo --db <tmp_path file> add hi`, run as a subprocess of `sys.executable` with `cwd=tmp_path` and `timeout=10`, exits `0` with `Added task 1: hi` on standard output.

**Verification:**
*   **Goal:** Verify complete CLI behavior, argument parsing, tabular output formatting, error status codes, standard error messaging, and module entry point execution.
*   **Success Criteria:**
    *   All test cases in `tests/test_cli.py` pass cleanly.
    *   Subprocess execution of `python -m todo` exits `0` with `Added task 1: hi`.
    *   No residual `todo.db` file is created outside of temporary directories during test runs.

## Carried from the directive

The text below is the directive's own, copied verbatim. Where it and the specification above differ, the text below governs. Each numbered case below is a test of every clause it states; a line above that names a case by number points to it and does not restate it.

2. **M2 - Command-Line Interface (Covers Contract §4.4 + §4.5).**
   `src/todo/cli.py` (`DEFAULT_DB`, `CliError`, `iso_datetime`, `parse_arguments`,
   `format_tasks`, `run`, `main`) and `src/todo/__main__.py`. Tests: `tests/test_cli.py`, holding
   Contract §7.1 #14–#24.
   *Must-carry:* the CLI signature pair is `parse_arguments(argv: list[str] | None = None) -> argparse.Namespace`
   and a synchronous `main(argv: list[str] | None = None) -> int` that runs
   `print(asyncio.run(run(args)))`. `main` does not catch `SystemExit`: an invalid command line
   exits `2` through argparse.
   *Must-carry:* the error lines, each on standard error and asserted by equality:
   `todo: error: no task with id {id}`, `todo: error: title must not be empty`, and
   `todo: error: cannot use database {args.db!r}: {exc}`; each returns `1`.
   *Must-carry:* `add "   "` fails exactly as `add ""` does: standard error
   `todo: error: title must not be empty`, exit `1`, no task added. REQUIRED test, by property:
   both return `1` with that line, and `list` then prints `No tasks.`
   *Must-carry:* the output lines `Added task {id}: {title}`, `Completed task {id}: {title}`,
   `Removed task {id}` and `No tasks.`
   *Must-carry:* the `--due` error text
   `invalid ISO-8601 datetime: {text!r} (example: 2030-01-31T17:00 or 2030-01-31T17:00:00+02:00)`.
   *Must-carry:* the list table: cells joined by two spaces; `ID` right-aligned, `DUE`
   left-aligned, each to its widest cell or header; `S` is `x`, `!` or a space; `DUE` is local
   time as `%Y-%m-%d %H:%M` or `-`. REQUIRED test, by property: with the local time zone UTC, the
   two tasks of §4.4's example render exactly as its table.
   *Must-carry:* `--db` is a global option before the command, defaulting to `todo.db` in the
   current directory. REQUIRED test, by property: after `monkeypatch.chdir(tmp_path)`,
   `main(["add", "here"])` creates `tmp_path / "todo.db"`.
   *Must-carry:* REQUIRED test, by property: `python -m todo` run as a subprocess with
   `cwd=tmp_path` and `timeout=10` exits `0` and prints `Added task 1: hi`.
   **Budget:** ~200 lines, ~200s.
