### Milestone 2: Command-Line Interface

**Objective:**
Implement the user-facing command-line interface and entry points for `todo`, providing commands to add, list, complete, and remove tasks from SQLite storage, along with full test coverage for CLI parsing, output formatting, error handling, and subprocess invocation.

**Strategic Context:**
*   **Current State:** M1 established `pyproject.toml`, package metadata in `src/todo/__init__.py`, domain models and time normalization in `src/todo/models.py`, and asynchronous storage in `src/todo/storage.py`.
*   **Target State:** Complete the application by adding `src/todo/cli.py` and `src/todo/__main__.py`, connecting the CLI entry points to `TaskStore`, and verifying all command line operations and error scenarios in `tests/test_cli.py`.

---

### Specification: Command-Line Interface (`src/todo/cli.py`)
**Target File(s):** `src/todo/cli.py`

*   **Constants and Helpers:**
    *   `DEFAULT_DB = "todo.db"` — relative to the current working directory.
    *   `class CliError(Exception)` — user-facing runtime error.
    *   `iso_datetime(text: str) -> datetime`: parses `text` using `datetime.fromisoformat(text)`. On `ValueError`, raises `argparse.ArgumentTypeError(f"invalid ISO-8601 datetime: {text!r} (example: 2030-01-31T17:00 or 2030-01-31T17:00:00+02:00)")`.

*   **Argument Parsing:**
    *   Signature: `parse_arguments(argv: list[str] | None = None) -> argparse.Namespace`
    *   Returns `parser.parse_args(argv)`.
    *   Parser configuration:
        *   `prog="todo"`
        *   `description="A small to-do list."`
        *   Global option before command: `--db`, `default=DEFAULT_DB`, `metavar="PATH"`, help: `SQLite database file (default: todo.db in the current directory)`.
        *   Subparsers with `dest="command"`, `required=True`, `metavar="COMMAND"`:

        | command | help | arguments |
        |---|---|---|
        | `add` | `add a task` | positional `title` (help: `task title`); `--due`, `type=iso_datetime`, `metavar="DATETIME"`, help: `due time, ISO-8601 (times without a UTC offset are local time)` |
        | `list` | `list tasks` | `--overdue`, `action="store_true"`, help: `only tasks that are not done and past due` |
        | `done` | `mark a task as done` | positional `id`, `type=int` |
        | `rm` | `remove a task` | positional `id`, `type=int` |

*   **Task Output Formatting:**
    *   Signature: `format_tasks(tasks: Sequence[Task]) -> str`
    *   When `tasks` is empty, returns exactly: `No tasks.`
    *   When tasks exist, produces a header line followed by one line per task in the order given, joined by `\n` without a trailing newline.
    *   Each line has four cells separated by two spaces (`  `):
        1.  `ID`: the task id, right-aligned to the width of the longest id or of `ID`, whichever is wider.
        2.  `S`: single status character: `x` if `task.done` is `True`; `!` if `task.is_overdue()` is `True`; a single space ` ` otherwise.
        3.  `DUE`: `task.due_at` displayed in local time formatted as `%Y-%m-%d %H:%M`, or `-` if `due_at` is `None`, left-aligned to the width of the longest such cell or of `DUE`, whichever is wider.
        4.  `TITLE`: task title as stored.
    *   Header line uses `ID`, `S`, `DUE`, and `TITLE` aligned using the exact same column width rules.
    *   Example with local time zone UTC:
```text
ID  S  DUE               TITLE
 1     2030-01-31 17:00  Write report
 2     -                 Buy milk
```

*   **Command Execution:**
    *   Signature: `async def run(args: argparse.Namespace) -> str`
    *   Opens `TaskStore(args.db)` using `async with store:`.
    *   Dispatches by `args.command`:

        | command | output | error |
        |---|---|---|
        | `add` | `Added task {id}: {title}` | a `pydantic.ValidationError` from the store becomes `CliError("title must not be empty")` |
        | `list` | `format_tasks(await store.list(overdue=args.overdue))` | — |
        | `done` | `Completed task {id}: {title}` | no such id (`res is None`): `CliError(f"no task with id {id}")` |
        | `rm` | `Removed task {id}` | no such id (`res is False`): `CliError(f"no task with id {id}")` |

*   **Synchronous Entry Point:**
    *   Signature: `main(argv: list[str] | None = None) -> int`
    *   Calls `args = parse_arguments(argv)`, then `print(asyncio.run(run(args)))`, and returns `0`.
    *   Exception handling:
        *   Catches `CliError`: prints `todo: error: {exc}` to `sys.stderr` and returns `1`.
        *   Catches `sqlite3.Error` or `OSError`: prints `todo: error: cannot use database {args.db!r}: {exc}` to `sys.stderr` and returns `1`.
        *   `SystemExit` from `argparse` is NOT caught; an invalid command line exits `2` directly via `argparse`.
        *   Binary prohibition: `main` catches NO OTHER exception; any other error propagates unhandled.
    *   Execution guard at end of file:
        ```python
        if __name__ == "__main__":
            sys.exit(main())
        ```

---

### Specification: Executable Module (`src/todo/__main__.py`)
**Target File(s):** `src/todo/__main__.py`

*   **Requirements:**
    *   Executable entry point for `python -m todo`.
    *   Must contain exactly:
        ```python
        import sys

        from .cli import main

        sys.exit(main())
        ```

---

### Specification: Package File Inventory
**Target Scope:** `src/todo/`
*   Binary prohibition: `src/todo/` must contain strictly the five modules: `__init__.py`, `models.py`, `storage.py`, `cli.py`, `__main__.py`, and no other module or helper file.

---

**Acceptance Criteria:**
1.  `main(["--db", db, "add", "x", "--due", "next tuesday"])` raises `SystemExit` with code `2`, and standard error contains `invalid ISO-8601 datetime: 'next tuesday'`.
2.  `done 7` and `rm 7` on an empty database each return `1` with standard error exactly `todo: error: no task with id 7\n`.
3.  `add ""` and `add "   "` each return `1` with standard error exactly `todo: error: title must not be empty\n`, and `list` afterwards prints exactly `No tasks.`
4.  `--db <tmp_path>/nope/x.db list` (a directory that does not exist) returns `1`; standard error starts with `todo: error: cannot use database ` and holds no `Traceback`.
5.  `add "write tests"` prints `Added task 1: write tests`; `done 1` prints `Completed task 1: write tests`; `list` then shows `x` in the `S` cell; `rm 1` prints `Removed task 1`; `list` then prints exactly `No tasks.`; each returns `0`.
6.  In the zone `UTC` (set as §5.3 sets the fixed zone), the two tasks of §4.4's example produce exactly that table.
7.  In the fixed zone (`Etc/GMT-2`), `list` over one task due `2030-01-31T17:00:00Z` shows `2030-01-31 19:00` in its `DUE` cell.
8.  Over a past-due task, a future task, a past-due done task and an undated task: `list --overdue` prints only the past-due task's title; `list` shows `!` in the past-due task's `S` cell, `x` in the done task's, and a space in the future and undated tasks'.
9.  `format_tasks` over two undated tasks with ids `7` and `100` and titles `a` and `b` returns exactly `" ID  S  DUE  TITLE\n  7     -    a\n100     -    b"`.
10. `--due` accepts `2030-01-01T10:00:00+02:00`, `2030-01-01T10:00:00Z` and `2030-01-01`, each returning `0`.
11. `main([])` raises `SystemExit` with code `2`.
12. After `monkeypatch.chdir(tmp_path)`, `main(["add", "here"])` returns `0` and creates `tmp_path / "todo.db"`.
13. `python -m todo --db <tmp_path file> add hi`, run as a subprocess of `sys.executable` with `cwd=tmp_path` and `timeout=10`, exits `0` with `Added task 1: hi` on standard output.
14. With `TaskStore.list` patched to raise `KeyError`, `main(["--db", db, "list"])` raises `KeyError`.
15. With `COLUMNS=200` in the environment, `parse_arguments(["--help"])` raises `SystemExit` with code `0`, and its standard output contains `A small to-do list.`, the `--db` help and the four subcommand helps of §4.4; `parse_arguments(["add", "--help"])` output contains `task title` and the `--due` help; `parse_arguments(["list", "--help"])` output contains the `--overdue` help.

---

**Verification:**
*   **Goal:** Verify CLI argument parsing, task rendering, command execution, error reporting to stderr, exit statuses, database location handling, and module execution via `python -m todo`.
*   **Success Criteria:**
    *   All tests in `tests/test_cli.py` pass without failures.
    *   All prior tests in `tests/test_models.py` and `tests/test_storage.py` continue to pass.
    *   Running the test suite leaves no `todo.db` in the repository root or execution directory.
    *   Subprocess execution of `python -m todo` completes within 10 seconds and exits 0.

## Carried from the directive

The text below is the directive's own, copied verbatim. Where it and the specification above differ, the text below governs. Each numbered case below is a test of every clause it states; a line above that names a case by number points to it and does not restate it.

2. **M2 - Command-Line Interface (Covers Contract §4.4 + §4.5).**
   `src/todo/cli.py` (`DEFAULT_DB`, `CliError`, `iso_datetime`, `parse_arguments`,
   `format_tasks`, `run`, `main`) and `src/todo/__main__.py`. Tests: `tests/test_cli.py`, holding
   Contract §7.1 #17–#31.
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
   *Must-carry:* `main` catches only `CliError`, `sqlite3.Error` and `OSError`. REQUIRED test, by
   property: with `TaskStore.list` patched to raise `KeyError`, `main` raises `KeyError`.
   *Must-carry:* the output lines `Added task {id}: {title}`, `Completed task {id}: {title}`,
   `Removed task {id}` and `No tasks.`
   *Must-carry:* the `--due` error text
   `invalid ISO-8601 datetime: {text!r} (example: 2030-01-31T17:00 or 2030-01-31T17:00:00+02:00)`.
   *Must-carry:* the list table: cells joined by two spaces; `ID` right-aligned, `DUE`
   left-aligned, each to its widest cell or header; `S` is `x`, `!` or a space; `DUE` is local
   time as `%Y-%m-%d %H:%M` or `-`. REQUIRED test, by property: with the local time zone UTC, the
   two tasks of §4.4's example render exactly as its table. REQUIRED tests, by property: in
   `Etc/GMT-2`, a task due `2030-01-31T17:00:00Z` shows `2030-01-31 19:00`; `list` shows `!` for
   a past-due task, `x` for a done one and a space otherwise; and two undated tasks with ids `7`
   and `100` render as exactly `" ID  S  DUE  TITLE\n  7     -    a\n100     -    b"`.
   *Must-carry:* the parser's help strings are the literals of §4.4. REQUIRED test, by property:
   with `COLUMNS=200`, each appears in the `--help` output of `todo`, `todo add` or `todo list`.
   *Must-carry:* `src/todo/` holds exactly `__init__.py`, `__main__.py`, `cli.py`, `models.py` and
   `storage.py`: `format_tasks` and the parser live in `cli.py`, and there is no other module.
   *Must-carry:* `--db` is a global option before the command, defaulting to `todo.db` in the
   current directory. REQUIRED test, by property: after `monkeypatch.chdir(tmp_path)`,
   `main(["add", "here"])` creates `tmp_path / "todo.db"`.
   *Must-carry:* REQUIRED test, by property: `python -m todo` run as a subprocess with
   `cwd=tmp_path` and `timeout=10` exits `0` and prints `Added task 1: hi`.
   **Budget:** ~200 lines, ~200s.
