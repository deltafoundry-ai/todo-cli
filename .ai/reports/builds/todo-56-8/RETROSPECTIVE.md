# Retrospective Log

## Milestone 2 - Command-Line Interface
**Completed**: 2026-12-16

### Summary
I added the user-facing CLI. `src/todo/cli.py` holds `DEFAULT_DB`, `CliError`, `iso_datetime`, `parse_arguments`, `format_tasks`, `run` and `main`. `src/todo/__main__.py` has the exact prescribed four-line content. `tests/test_cli.py` covers all 18 acceptance criteria (Contract §7.1 #17–#34). The full suite passes (56 tests), `src/todo/` holds only the five prescribed modules, and no `todo.db` is left in the build root.

### Technical Note
- `iso_datetime` parses with `datetime.fromisoformat`, then runs `ensure_utc` only to range-check. It returns the original, unconverted value. Both `ensure_utc` failures (`ValueError`, `OverflowError`) and the bounds `[1000-01-02T00:00Z, 9999-12-31T00:00Z)` map to the same `argparse.ArgumentTypeError("due time out of range: …")`, so argparse exits `2`.
- `main` is synchronous and wraps only `asyncio.run(run(args))` in the `try`, catching `CliError` and `sqlite3.Error`. `print(output, flush=True)` sits outside it with its own `except BrokenPipeError`, which runs `os.dup2` onto stdout and returns `1`. Every other exception, including a non-pipe `OSError` from `print`, propagates.
- `run` range-checks `done` and `rm` ids against the int64 bounds before the store sees them. `add` turns a `pydantic.ValidationError` from `store.add` into `CliError("title must not be empty")`, so `"   "` is rejected by the M1 `Task` validator and not by CLI code.
- `format_tasks` builds the dues first, then sizes `ID` and `DUE` from the widest cell or header. It renders due times with `astimezone()`, so the local zone comes from `TZ`. The tests set it through the prescribed `fixed_zone` form, plus a `utc_zone` fixture of the same shape.
- The tests run `main([...])` against `tmp_path` databases. Two real subprocess tests, for `python -m todo` and for the closed-pipe stdout, use `cwd=tmp_path` and `timeout=10`.

### Assumptions & Spec Gaps (REQUIRED)
No declarations. Test 1 (cross-module observability): "Specification: CLI Module" and the carried directive text prescribe the function signatures, the exact error and output lines, the argparse literals (`prog`, metavars, help strings) and the exit-code behaviour. Test 2 (consumer contracts): the only consumer is the `TaskStore` and `Task` API from M1, whose signatures I read in the tree. Test 3 (cross-milestone signals): none cross a milestone boundary beyond `todo.db` as the default file name, which the spec names. Test 4 (live boundary): the live surfaces are SQLite, argparse, the process exit path and a closed stdout pipe. The tests exercise them for real, through `python -m todo` subprocesses (`Added task 1: hi`, and exit `1` with empty stderr on a closed pipe) and a real `tmp_path` database. Nothing is mocked except `TaskStore.list` and `sys.stdout`, which the spec itself prescribes as fault injection. The remaining choices are internal: the absolute `todo.` imports, the unreachable `unknown command` fallback `CliError` at the end of `run` (argparse requires a command), and the `utc_zone` fixture, which the spec's UTC test needs and which has no downstream effect.

### Pattern Adherence Report
*   **Pattern Used:** Canonical CLI Signature — `argv: list[str] | None = None`.
    *   **Adherence:** Confirmed. `parse_arguments` and a sync `main` both take `argv`. `main` is sync because nothing in its body awaits, and it uses `asyncio.run` only around `run`.
*   **Pattern Used:** Single-Writer-with-Result-Propagation.
    *   **Adherence:** Not applicable. The CLI writes no output paths.
*   **New Pattern Created:** No.

### Phase 1 Execution Analysis
None. Phase 1 was short (54.5s) and the spec was prescriptive. Phase 1 removed one trivial `DEFAULT_DB` placeholder test, and the tree needed nothing else. The `.claude/*.jsonl` event logs again show as modified files next to the source.

### Future Improvements (Optional)
- `test_status_column_and_overdue_filter` uses fixed dates (`2000-01-01`, `2999-01-01`). They stay correct for centuries. A frozen clock would remove the dependence on the real date if the model ever gains one.

## Milestone 1 - Package, Model and Storage
**Completed**: 2026-12-16

### Summary
I created the `todo` package foundation. `src/todo/__init__.py` is the five prescribed lines and exposes `__version__`. `src/todo/models.py` holds `ensure_utc`, `Task` and `Task.is_overdue`. `src/todo/storage.py` holds the schema and the async `TaskStore` (`add`, `get`, `list`, `mark_done`, `remove`, `db`). `tests/test_models.py` and `tests/test_storage.py` cover Contract §7.1 #1–#16 in 19 test functions or parametrized cases. `pyproject.toml` and `README.md` are untouched. The suite passes (19 passed), and no `todo.db` is left in the build root.

### Technical Note
- Datetimes are written by `_fmt` (`ensure_utc(value).strftime("%Y-%m-%dT%H:%M:%S.%f+00:00")`), so every stored value has six fractional digits and a `+00:00` suffix. The overdue filter in `TaskStore.list` compares `due_at < ?` in SQL against `_fmt(now)`. Both sides share one fixed-width format, so text order equals instant order.
- Reads go through `_to_task`, which parses with `datetime.fromisoformat` and builds a `Task`, so the model validator re-normalises to UTC on every read.
- `TaskStore.__aenter__` closes the connection if schema setup fails. `__aexit__` swaps `self._db` to `None` before closing, so `.db` raises the prescribed `RuntimeError` after any exit path.
- `add` builds a `Task` (with a placeholder `id=0`) before any SQL runs, so `pydantic.ValidationError` propagates and nothing is written. It then inserts and returns the task read back through `get(cursor.lastrowid)`.
- The tests run `asyncio.run(...)` directly, because `pytest-asyncio` is not a declared dev dependency. Each of the two test files defines its own `fixed_zone` fixture with the prescribed structure.

### Assumptions & Spec Gaps (REQUIRED)
No declarations. Test 1 (cross-module observability): the spec fixed the signatures, the table schema, the stored text format and the exact `RuntimeError` message. These are what the later CLI milestones will consume. Test 2 (consumer contracts): the field names, defaults, return shapes (`Task | None`, `bool`, `list[Task]`) and the overdue ordering are all stated in "Specification: Task Domain Model" and "Specification: Asynchronous Storage Engine". Test 3 (cross-milestone signals): the only signals are the `RuntimeError` text and the datetime format, and both are quoted literally. Test 4 (live boundary): the only live boundary is SQLite through `aiosqlite`, and the tests exercise it for real, on `:memory:` and `tmp_path` files; no mocks are involved. The one real silence, validating in `add` by constructing a `Task` with a placeholder `id=0`, is internal. The spec fixes the observable behaviour (error type, no row written), and no other module can see the placeholder.

### Pattern Adherence Report
*   **Pattern Used:** Module Logger Binding.
    *   **Adherence:** Not applicable. Neither module logs, and the spec prescribes no log lines.
*   **Pattern Used:** Async Resource Cleanup via try/finally.
    *   **Adherence:** Confirmed in spirit. `__aexit__` always closes and clears the connection, and `__aenter__` closes it if setup fails. The tests use `async with`.
*   **New Pattern Created:** No.

### Phase 1 Execution Analysis
None. Phase 1 was short (37.6s) and the spec was prescriptive. One thing to note: the `.claude/*.jsonl` event logs appear as staged files in the working tree, alongside the source files.

### Future Improvements (Optional)
- Declare `pytest-asyncio` as a dev dependency if later milestones add many async tests. Until then, `asyncio.run` in test bodies works.
