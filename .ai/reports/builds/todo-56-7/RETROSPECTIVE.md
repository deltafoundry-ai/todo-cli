# Retrospective Log

## Milestone 2 - Command-Line Interface
**Completed**: 2026-12-16

### Summary
I wrote `src/todo/cli.py` (`DEFAULT_DB`, `CliError`, `iso_datetime`, `parse_arguments`, `format_tasks`, `run`, `main`) and `src/todo/__main__.py` (the four prescribed lines). `tests/test_cli.py` holds 21 test functions covering Contract §7.1 #17–#34, including the two subprocess tests (`python -m todo … add`, and `list` with a closed-read-end pipe on stdout), the patched-`TaskStore.list` propagation tests, the `ENOSPC` test, and the fixed-zone tests. The whole suite passes (51 tests), `src/todo/` holds exactly the five prescribed modules, and no `todo.db` was left in the build root.

### Technical Note
- `iso_datetime` returns `datetime.fromisoformat(text)` unconverted. It runs `ensure_utc` only to validate: `ValueError`/`OverflowError` from it, or an instant outside `[0001-01-02T00:00Z, 9999-12-31T00:00Z)`, becomes `ArgumentTypeError("due time out of range: …")`. The one range check is done on the UTC instant, so any accepted value can be rendered in any local zone by `format_tasks`.
- `main` is synchronous. `asyncio.run(run(args))` sits inside a `try` that catches only `CliError` and `sqlite3.Error`. `print(output, flush=True)` sits outside it, in its own `try` that catches only `BrokenPipeError`, runs `os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())` and returns `1` silently. `SystemExit` and other `OSError`s propagate.
- `run` range-checks `args.id` for `done`/`rm` against the signed 64-bit range before opening the store, so an out-of-range id raises `CliError("no task with id …")` without reaching SQLite. `add` converts `pydantic.ValidationError` from `store.add` to `CliError("title must not be empty")`.
- `format_tasks` builds the header as a row and formats every row with the same f-string (`ID` right-aligned, `DUE` left-aligned, widths from the widest cell or header). `due_at` is shown through `.astimezone()` (local time). The last line of `run` (`raise CliError("unknown command …")`) is unreachable, because argparse requires a command; it is only a guard.

### Assumptions & Spec Gaps (REQUIRED)
No declarations — the milestone and the carried directive text prescribed every behaviour another module or consumer observes: the literal help/metavar strings, the error lines (whole or by prefix), the exit-code table, the `iso_datetime` return and range rules, the `main`/`parse_arguments` signatures, the `print`/`BrokenPipeError` handling, the exact `__main__.py` contents, the module set, and the table rules with two worked examples (acceptance #6 and #9 pin the layout, and the example table is also spelled out in the carried section). Test 4 is covered: the subprocess tests run `python -m todo` for real, including a real closed pipe, and SQLite and `time.tzset()` are not mocked. The only patched boundaries (`TaskStore.list`, `sys.stdout.write`) are ones the spec itself prescribes patching. Phase 1 reported it did not have Contract §4.4; it built from the milestone text, which restates every literal I could compare, and the tests I ran against the carried example table pass.

### Pattern Adherence Report (optional)
*   **Pattern Used:** Canonical CLI Signature — `argv: list[str] | None = None`
    *   **Adherence:** Confirmed. `parse_arguments` and the sync `main` take `argv: list[str] | None = None`. `main` awaits nothing itself, and `asyncio.run` is called inside it, so there is no `async def main`.
*   **Pattern Used:** Module Logger Binding
    *   **Adherence:** Not applicable. `cli.py` logs nothing.
*   **New Pattern Created:** No.

### Phase 1 Execution Analysis
None. Phase 1 took under a minute and the milestone fit its ~200-line budget. I re-ran the suite in Phase 2 and it passed, with no `todo.db` left behind.

### Future Improvements (Optional)
- Phase 1 noted that Contract §4.4 was not available to it. The milestone should keep restating the literals it needs (it did here), so a build that cannot see the contract can still be graded against it.
- The unreachable `raise CliError("unknown command …")` at the end of `run` could be removed if the spec allowed a `match`/`else`-less structure; it is harmless.

## Milestone 1 - Package, Model and Storage
**Completed**: 2026-12-16

### Summary
I created the `todo` package foundation. `src/todo/__init__.py` is the five prescribed lines. `src/todo/models.py` holds `ensure_utc`, the `Task` model with its UTC and title validators, and `Task.is_overdue`. `src/todo/storage.py` holds the schema and the async `TaskStore` context manager with `add`, `get`, `list`, `mark_done` and `remove`. `tests/test_models.py` and `tests/test_storage.py` cover acceptance items 1–16 (21 tests, all green). `pyproject.toml` and `README.md` are untouched.

### Technical Note
- `TaskStore.list(overdue=True, ...)` compares `due_at < ?` on the stored text in SQL. `now` is formatted with `_format`, which runs `ensure_utc` and then `strftime("%Y-%m-%dT%H:%M:%S.%f+00:00")`. Every stored value and the comparison parameter therefore share one fixed-width format, so a text comparison matches instant ordering. Ordering is `due_at, id`.
- `add` builds a `Task(id=0, ...)` first, as a placeholder that only runs validation, so a `pydantic.ValidationError` propagates before any SQL. The real id comes from `cursor.lastrowid`, and the returned task is read back through `_fetch`.
- `__aenter__` closes the connection and re-raises if schema setup fails. `__aexit__` swaps `self._db` to `None` before closing, so `.db` raises `RuntimeError("TaskStore is not open; use 'async with'")` after any exit path.
- The tests are plain functions that call `asyncio.run`, because the venv has no `pytest-asyncio` and `pyproject.toml` is frozen. `storage.py` uses `from __future__ import annotations`, so the `list` method does not shadow the builtin in later annotations such as `list[Task]`.

### Assumptions & Spec Gaps (REQUIRED)
No declarations — the spec prescribed every observable seam: the `Task` fields and defaults, the `ensure_utc` and `is_overdue` signatures, the `TaskStore` method signatures and return types (including `None` and `bool` for missing ids), the exact `RuntimeError` message, the stored datetime format, the schema SQL, and the `fixed_zone` fixture text. Tests 1–3 are satisfied by those sections and the carried directive text. Test 4 holds because nothing in this milestone crosses a live LLM or external-process boundary: SQLite and `time.tzset()` are exercised for real, with no mocks. The remaining choices (the `id=0` validation placeholder, the `asyncio.run` test helper, private helper names) are internal and have no downstream effect.

### Pattern Adherence Report (optional)
*   **Pattern Used:** Declared Dependencies
    *   **Adherence:** Confirmed. The code imports only `aiosqlite`, `pydantic` and the standard library. All are already declared in the untouched `pyproject.toml`.
*   **New Pattern Created:** No.

### Phase 1 Execution Analysis
None. Phase 1 was short and unremarkable, and the milestone fit its budget. I re-ran the suite in Phase 2 and it passed.

### Future Improvements (Optional)
- If later milestones want `async def` tests, `pytest-asyncio` would need to be added to the `dev` extra. M1 deliberately left `pyproject.toml` frozen.
