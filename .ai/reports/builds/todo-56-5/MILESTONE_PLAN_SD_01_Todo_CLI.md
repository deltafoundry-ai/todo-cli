# Plan: SD-01 Todo CLI

**Source:** SD-01 Contract `SD_01_Todo_CLI.contract.md` — the source of truth for every
prescription (signatures, literals, tests). This plan carries milestone structure only; **where
this plan and the Contract disagree on a prescriptive detail, follow the Contract.**

**Starting Number:** 1

**Global sections:** §1 + §2 + §3 + §5 + §6 + §7.1 + §8
**Gate sections:** §7.2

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


**[END-OF-DIRECTIVE GATE — §7.2 of `SD_01_Todo_CLI.contract.md`.]**
