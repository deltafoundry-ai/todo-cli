# Retrospective Log

## Milestone 2 - Command-Line Interface
**Completed**: 2026-12-15

### Summary
I wrote `src/todo/cli.py` (`DEFAULT_DB`, `CliError`, `iso_datetime`, `parse_arguments`, `format_tasks`, `run`, `main`) and `src/todo/__main__.py` (the four prescribed lines). `tests/test_cli.py` covers all 15 acceptance criteria. The suite passes (40 tests), no `todo.db` is left in the build root, and `src/todo/` holds only the five prescribed modules.

### Technical Note
- `run` is `async` and opens `TaskStore(args.db)` with `async with`, so the connection closes on every path. `main` is sync and calls `asyncio.run(run(args))` inside the `try`. `parse_arguments` is called before the `try`, so argparse's `SystemExit` is never caught.
- `main` catches only `CliError`, and `(sqlite3.Error, OSError)`; both return `1` after printing to `sys.stderr`. Any other exception, such as the `KeyError` of acceptance criterion 14, propagates.
- `run` turns the `pydantic.ValidationError` from `store.add` into `CliError("title must not be empty")`. This covers `""` and `"   "` because the model validates the title before any row is written. I read the real `TaskStore` and `Task` first: `mark_done` returns `Task | None` and `remove` returns `bool`.
- `format_tasks` converts `due_at` with `astimezone()` (local zone) at format time. The tests set the zone through `TZ` and `time.tzset()` fixtures (`UTC`, `Etc/GMT-2`) and restore it afterwards.
- The tests use `tmp_path` databases only. The subprocess test uses `cwd=tmp_path` and `timeout=10`. One test patches `run` to return a sentinel and asserts that `main` prints it.

### Assumptions & Spec Gaps (REQUIRED)
**Base-case evaluation:**
1. *Cross-module observability:* the spec prescribes every signature, output line and error line, and all of them are quoted literally. The table layout is given with an example and exact width rules.
2. *Consumer contracts:* the only consumers are the tests and the `python -m todo` process. Their inputs are the argparse help literals, the output lines and the exit codes, and the spec states all of them.
3. *Cross-milestone signals:* this is the last milestone. The only cross-boundary string is the `todo.db` default, which is named.
4. *Live execution boundary:* the tests do not mock SQLite or the subprocess boundary. They run the real `TaskStore` on `tmp_path` files and run a real `python -m todo` subprocess with `sys.executable`. The only patches are `TaskStore.list` (to raise) and `run` (the sentinel test).

No declarations. The spec prescribed every behavior observable to a test consumer. The remaining choices are internal: the private row-tuple layout in `format_tasks`, the module imports and the fixture names. None changes observable behavior.

### Pattern Adherence Report (optional)
*   **Pattern Used:** Canonical CLI Signature — `argv: list[str] | None = None`
    *   **Adherence:** Confirmed. `parse_arguments` and `main` take `argv: list[str] | None = None`. `main` is sync because its body awaits nothing, and it uses `sys.exit(main())` as the guard.
*   **Pattern Used:** Single-Writer-with-Result-Propagation
    *   **Adherence:** Confirmed in spirit. There is no output path, but `main` prints exactly the string `run` returns, and a test patches `run` to a sentinel to prove it.
*   **New Pattern Created:** No.

### Phase 1 Execution Analysis
None. Phase 1 finished in about 44 seconds, and the milestone was well scoped.

### Future Improvements (Optional)
- None.

## Milestone 1 - Package, Model and Storage
**Completed**: 2026-12-15

### Summary
I wrote the `todo` package foundation: `src/todo/__init__.py` (`__version__ = version("todo")`), `src/todo/models.py` (`ensure_utc`, `Task`, `Task.is_overdue`) and `src/todo/storage.py` (the `tasks` schema and the `TaskStore` async context manager with `add`, `get`, `list`, `mark_done`, `remove` and the `db` property). `pyproject.toml` already matched Contract §4.1, so I left it, and `README.md`, untouched. `tests/test_models.py` and `tests/test_storage.py` cover Contract §7.1 #1–#16. The suite passes (20 tests) and leaves no `todo.db` in the build root.

### Technical Note
- Datetimes are stored as text with `_DT_FORMAT = "%Y-%m-%dT%H:%M:%S.%f+00:00"` (helper `_to_text`, which runs the value through `ensure_utc` first). `list(overdue=True)` compares `due_at < ?` in SQL against `_to_text(now)`, so the filter works on the stored text form and every value carries six fractional digits.
- `add` builds `Task(id=0, ...)` before any SQL. A blank title or bad `due_at` raises `pydantic.ValidationError` and writes no row. After the insert it commits, then returns `await self.get(cursor.lastrowid)`, so the caller gets the database's view of the row.
- `__aenter__` closes the connection and re-raises if the schema step fails. `__aexit__` swaps `self._conn` for `None` and then closes the old connection, so the store ends up closed and cleared on both normal and exceptional exits. Both modules use `from __future__ import annotations` because the method `TaskStore.list` shadows the builtin `list` in the class body.
- The tests call `asyncio.run(...)` directly, since `pytest-asyncio` is not in the `dev` extra that Contract §4.1 fixes. The timezone tests use a fixture that sets `TZ=Etc/GMT-2` through `monkeypatch.setenv` and calls `time.tzset()` on setup and teardown.

### Assumptions & Spec Gaps (REQUIRED)
**Base-case evaluation:**
1. *Cross-module observability:* the spec names every method on `TaskStore`, its signature and its return (`Task | None`, `bool`, `list[Task]`). It also prescribes the exact `RuntimeError` text and the `db` property. A later CLI milestone can build on these without guessing.
2. *Consumer contracts:* the "Datetime Serialization" and "Database Schema" blocks give the stored format, the column names and the `done` 0/1 encoding in full. The `Task` field table gives the model shape.
3. *Cross-milestone signals:* no new filename, state key or signal string crosses a milestone boundary here. The only shared strings are the error message and the datetime format, and both are quoted literally.
4. *Live execution-boundary:* there is no LLM or external subprocess. The real `aiosqlite`/SQLite is used, on `:memory:` or `tmp_path` files, and the tests run against it directly. The tests mock nothing at that boundary.

No declarations — the milestone spec and its carried section prescribed every behavior another module or test consumer can observe. The choices left open are internal: the placeholder `id=0` used to validate in `add`, the re-read of the row after insert, the `from __future__` import, and the helper names `_to_text` and `_row_to_task`. None of them changes behavior a later milestone can see.

### Pattern Adherence Report (optional)
*   **Pattern Used:** Declared Dependencies
    *   **Adherence:** Confirmed. The code imports only `aiosqlite` and `pydantic` at runtime, both in `pyproject.toml`'s `dependencies`. The tests use `pytest` only.
*   **Pattern Used:** Async Resource Cleanup via try/finally
    *   **Adherence:** Confirmed in the form this context needs: the store is a context manager whose `__aexit__` always closes the connection, and `__aenter__` closes it if setup fails. The tests close every store through `async with`.
*   **New Pattern Created:** No.

### Phase 1 Execution Analysis
None. Phase 1 finished in about 40 seconds, and the milestone was well scoped.

### Future Improvements (Optional)
- If a later milestone needs async tests, add `pytest-asyncio` to the `dev` extra in the contract. Until then `asyncio.run` in the tests is the pattern.
