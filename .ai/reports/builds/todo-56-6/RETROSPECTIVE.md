# Retrospective Log

## Milestone 2 - Command-Line Interface
**Completed**: 2026-12-15

### Summary
I wrote `src/todo/cli.py` (`DEFAULT_DB`, `CliError`, `iso_datetime`, `parse_arguments`, `format_tasks`, `run`, `main`), `src/todo/__main__.py` (the exact prescribed four lines) and `tests/test_cli.py` (22 test functions covering acceptance criteria #17–#34, plus a check that `src/todo/` holds exactly the five prescribed files). The full suite is 53 tests, all passing under `.venv/bin/pytest`. `src/todo/` holds only the five prescribed modules, and no `todo.db` was left in the build root.

### Technical Note
- `main` is synchronous and calls `asyncio.run(run(args))` inside a `try` that catches only `CliError` and `sqlite3.Error`. The `print(output, flush=True)` sits outside that `try`, with its own `except BrokenPipeError` that runs `os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())` and returns `1`. `KeyError`, `PermissionError` and an `OSError` with `ENOSPC` from `print` all propagate. `SystemExit` from argparse is not caught.
- `iso_datetime` raises `ArgumentTypeError` in two stages. A `ValueError` from `datetime.fromisoformat` gives the "invalid ISO-8601 datetime" message. A `ValueError` or `OverflowError` from `ensure_utc` gives "due time out of range". It then returns the parsed datetime as given, not the `ensure_utc` result, and the store normalizes it when it builds the `Task`.
- `run` checks the signed 64-bit range for `done` and `rm` before opening `TaskStore`, so an out-of-range id never reaches SQLite. `ValidationError` from `store.add` becomes `CliError("title must not be empty")`.
- `format_tasks` computes the `ID` and `DUE` widths from the header and every row, with `max(len("ID"), *…)`. It takes the status as `x` for a done task first, then `!` when `is_overdue()`, else a space. It converts `due_at` with `.astimezone()`, which uses the process's local zone, so the tests fix `TZ` with `tzset`.
- `cli.py` imports only `pydantic` (`ValidationError`) and the standard library, plus `todo.models` and `todo.storage`. `pyproject.toml` is untouched.

### Assumptions & Spec Gaps (REQUIRED)
No declarations. The spec prescribed every observable behaviour: the parser literals (`prog`, metavars, help strings), the table format and widths, the output and error lines, the exit statuses, the range guard, and which exceptions `main` catches and which propagate. The Carried section restated these as must-carry properties with named tests. The one silence is the return value of `iso_datetime`, which Phase 1 returns unconverted. That has no downstream effect, because `TaskStore.add` builds a `Task` whose validator calls `ensure_utc`, so the stored value is the same either way. Rubric test #4: the live boundaries here are SQLite and the Python subprocess. The tests exercise both for real: `python -m todo` runs as a `sys.executable` subprocess with `timeout=10` and `cwd=tmp_path`, including the closed-pipe case from #34. No LLM or network boundary is involved. The `TaskStore.list` patches in #30 are deliberate fault injection to prove propagation, and are not a stand-in for a live behaviour.

### Pattern Adherence Report (optional)
*   **Pattern Used:** Canonical CLI Signature — `argv: list[str] | None = None`
    *   **Adherence:** Confirmed. `parse_arguments` and a synchronous `main` take `argv: list[str] | None = None`. `main` awaits nothing itself, so it is sync with `asyncio.run` inside, as the spec prescribes.
*   **Pattern Used:** Module Logger Binding
    *   **Adherence:** Not applicable. `cli.py` logs nothing, and the spec prescribes no log line.
*   **New Pattern Created:** No.

### Phase 1 Execution Analysis
None. Phase 1 finished in about 58 seconds against a ~200s budget, with no sign of friction.

### Future Improvements (Optional)
- The spec could say whether `iso_datetime` returns the datetime as parsed or converted. The result is the same today, but the spec is silent.

## Milestone 1 - Package, Model and Storage
**Completed**: 2026-12-15

### Summary
I wrote `src/todo/__init__.py` (the prescribed five lines), `src/todo/models.py` (`ensure_utc`, `Task`, `Task.is_overdue`) and `src/todo/storage.py` (the schema and the async `TaskStore`), with `tests/test_models.py` (9 tests) and `tests/test_storage.py` (12 tests). The suite is 21 tests, all passing under `.venv/bin/pytest`. `pyproject.toml` and `README.md` are untouched, and `src/todo/` holds only the three prescribed modules. No `todo.db` was left in the build root.

### Technical Note
- Every datetime is normalized to aware UTC at the model boundary by `field_validator("created_at", "due_at")` calling `ensure_utc`. `storage._format_dt` renders it with `%Y-%m-%dT%H:%M:%S.%f+00:00`, so stored text always has six fractional digits and a `+00:00` suffix. `list(overdue=True)` compares `due_at < ?` as text in SQL, using the same formatter on `now`.
- `TaskStore.add` builds a `Task(id=0, ...)` before any SQL, so a blank title raises `pydantic.ValidationError` before a statement runs. It then inserts, commits, and returns `await self.get(lastrowid)`, so the result is hydrated from the written row.
- `__aenter__` closes the connection and re-raises if schema setup fails. `__aexit__` swaps `self._db` to `None` and closes the old connection, so `.db` raises `RuntimeError("TaskStore is not open; use 'async with'")` after a normal exit and after an exception exit.
- `pytest-asyncio` is not in the `dev` extra, and `pyproject.toml` must stay byte for byte as it is. The storage tests are therefore plain functions that run coroutines through `asyncio.run`. The `fixed_zone` fixture follows the prescribed `setenv`, `tzset`, `yield`, `undo`, `tzset` order.
- The datetime format helper lives in `storage.py` as private `_format_dt`, not in a separate module, to respect the prescribed layout.

### Assumptions & Spec Gaps (REQUIRED)
No declarations. The spec prescribed every cross-module and externally observable behaviour: the schema text, the datetime storage format, the `TaskStore` method signatures and return types, the `RuntimeError` message and the `ensure_utc` and `is_overdue` semantics. The Carried section restated the same must-carry properties, and no consumer-facing shape was left open. A few within-module choices have no downstream effect: `add` re-reads the row through `get`, `mark_done` returns `get` after the `UPDATE`, and the private helper names are my own. Rubric test #4 does not apply: the only external boundary is SQLite, and the tests use `:memory:` and `tmp_path` files against the real driver, not mocks.

### Pattern Adherence Report (optional)
*   **Pattern Used:** Declared Dependencies
    *   **Adherence:** Confirmed. The code imports only `aiosqlite` and `pydantic`, plus the standard library, and `pyproject.toml` is untouched.
*   **Pattern Used:** Async Resource Cleanup via try/finally
    *   **Adherence:** Confirmed. `__aenter__` closes the connection on setup failure, and `__aexit__` closes it on every exit path.
*   **New Pattern Created:** No.

### Phase 1 Execution Analysis
None. Phase 1 finished in about 39 seconds against a ~180-line budget, with no sign of friction.

### Future Improvements (Optional)
- The `dev` extra has no `pytest-asyncio`, so later async tests should keep using `asyncio.run`, or the spec should say so.
