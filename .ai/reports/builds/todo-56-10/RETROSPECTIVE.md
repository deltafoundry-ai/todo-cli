# Retrospective Log

## Milestone 2 - Command-Line Interface
**Completed**: 2026-12-16

### Summary
I wrote the command-line interface: `src/todo/__main__.py` (the five prescribed lines), `src/todo/cli.py` (`DEFAULT_DB`, `CliError`, `iso_datetime`, `parse_arguments`, `format_tasks`, `run`, `main`) and `tests/test_cli.py` (tests #17–#34, with #30–#33 parametrized). The full suite passes (55 tests under `.venv/bin/pytest`), no `todo.db` appears in the build root, and `src/todo/` holds exactly the five permitted files.

### Technical Note
- `main` is synchronous and wraps only `asyncio.run(run(args))` in the `try`. It catches `CliError` and `sqlite3.Error` there. The `print(output, flush=True)` sits outside that `try` with its own `except BrokenPipeError`, which runs `os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())` and returns `1`. `SystemExit` from argparse and every other exception propagate.
- `iso_datetime` parses with `datetime.fromisoformat`, runs `ensure_utc` (from `todo.models`) on the value, and maps `ValueError`/`OverflowError` and the `[1000-01-02T00:00Z, 9999-12-31T00:00Z)` bounds to `ArgumentTypeError("due time out of range: …")`. It returns the original unconverted value.
- The int64 range check lives in a private helper `_check_id`, called by both `done` and `rm` in `run` before the store is touched.
- `format_tasks` computes the ID and DUE cells first, then uses a local `line()` helper so the header and rows share the same width rules. DUE is `due_at.astimezone().strftime("%Y-%m-%d %H:%M")`.

### Assumptions & Spec Gaps (REQUIRED)
Base-case evaluation:
1. Cross-module observability: the spec prescribed every name, signature, message literal and exit code that another module or the tests observe (the "Command Execution" and "Main Entry Point" sections).
2. Consumer contracts: the table layout is given with a worked example and the width rules. The output lines are given as literals.
3. Cross-milestone signals: the `todo.cli:main` entry point was already named in M1. There is nothing else that crosses a milestone boundary.
4. Live execution-boundary: the tests use the real `aiosqlite` store and real subprocesses (`python -m todo`, and a closed-pipe run for #34). They mock nothing at the boundary, apart from patching `TaskStore.list` and `sys.stdout` where the spec prescribes it.

No declarations: the spec fixed the observable behavior, so the remaining choices are private helpers (`_check_id`, the `line()` closure, the `_DUE_MIN` and `_DUE_MAX` constants) with no downstream effect.

One process note, not a spec gap: Phase 1 did not have the text of Contract §7.1 in its tree. It built tests #17–#34 from the milestone's 18 acceptance criteria and the carried directive section. Those two carry the assertions in full, so I do not read this as a difference in arity.

### Pattern Adherence Report (optional)
*   **Pattern Used:** Canonical CLI Signature.
    *   **Adherence:** Confirmed. `parse_arguments(argv: list[str] | None = None)` and a sync `main(argv: list[str] | None = None) -> int`, because the body awaits nothing itself and uses `asyncio.run(run(args))`. Tests call `main([...])` directly, and the two process-boundary tests use `subprocess` with `cwd=tmp_path` and `timeout=10`.
*   **New Pattern Created:** No.

### Phase 1 Execution Analysis
None. Phase 1 finished in about 68 s with the suite green, well inside the ~200 s budget.

### Future Improvements (Optional)
- Copy the text of Contract §7.1 into the milestone, or state that the acceptance criteria replace it, so the implementing agent does not have to reconstruct the tests from the criteria.

## Milestone 1 - Package, Model and Storage
**Completed**: 2026-12-16

### Summary
I wrote the `todo` package foundation: `src/todo/__init__.py` (the five prescribed lines), `src/todo/models.py` (`ensure_utc`, `Task` with its validators and `is_overdue`) and `src/todo/storage.py` (the schema and the async `TaskStore`). `tests/test_models.py` and `tests/test_storage.py` cover acceptance criteria #1–#16. The full suite passes (26 tests under `.venv/bin/pytest`). `pyproject.toml` and `README.md` are untouched.

### Technical Note
- Datetimes are stored as text in `%Y-%m-%dT%H:%M:%S.%f+00:00` (`_fmt` in `storage.py`), so the overdue filter is a plain SQL text comparison, `due_at < ?`, as the spec requires.
- `TaskStore.__aenter__` catches `BaseException`. It awaits `connection.close()`, then joins `connection._thread` off the loop with `await asyncio.to_thread(connection._thread.join, 5)`, then re-raises. The join runs in a `finally` after the close.
- `TaskStore.add` builds a `Task(id=0, ...)` first to validate the input, then inserts. It re-reads the new row through `get(lastrowid)` so the returned `Task` matches what is stored.
- The suite has no async pytest plugin, and `pyproject.toml` is frozen. The async storage tests are therefore wrapped by a small `sync` decorator in `tests/test_storage.py` that runs them with `asyncio.run`.
- The `fixed_zone` fixture follows the spec's text.

### Assumptions & Spec Gaps (REQUIRED)
Base-case evaluation:
1. Cross-module observability: the spec prescribed the method names, signatures, return shapes and error message for `TaskStore` and `Task`. The only consumers in this milestone are the tests.
2. Consumer contracts: the stored column formats, schema SQL and ordering rules are given literally under "Schema Definition" and "Column Format Invariants".
3. Cross-milestone signals: the `todo.cli:main` entry point and `__version__` are named in the spec. Later milestones consume `TaskStore` and `Task` through the prescribed interface.
4. Live execution-boundary: the only live boundaries are the real `aiosqlite` worker thread and the real sqlite file. Phase 1's tests use them for real, with no mocks, and patch only the worker's queue timing, as the spec prescribes. Phase 1 reports it checked that the thread tests can fail: replacing the join with `pass` made the failed-open and corrupt-file tests fail.

One implementation silence is worth declaring, because it could change behavior in the thread-cleanup path:

-   **What I did:** In the `__aenter__` failure path, I call `connection._thread.join` only if `connection._thread.is_alive()`.
-   **What the spec said:** "join the connection's background worker thread off the event loop (accessing `connection._thread` via `await asyncio.to_thread(connection._thread.join, 5)`)", with no mention of a liveness check.
-   **What I inferred:** The join is skipped when the worker has already exited. A thread that is already dead has nothing to join, so skipping it is equivalent.
-   **Why I inferred it:** Joining a finished thread is a no-op, so the guard only avoids a needless thread-pool hop. `connection._thread` is a private attribute of `aiosqlite`, so reading it in a guard adds nothing the join itself would not already do.
-   **Suggested spec tightening:** State whether the join is unconditional or guarded by `is_alive()`.

### Pattern Adherence Report (optional)
*   **Pattern Used:** Module Logger Binding.
    *   **Adherence:** Confirmed for the binding only. `storage.py` binds `logger = logging.getLogger(__name__)` at module scope. No log call sites were prescribed by the spec.
*   **New Pattern Created:** No.

### Phase 1 Execution Analysis
None. Phase 1 finished in about 75 s with the suite green, which was within the ~200 s budget. The `sync` test decorator is a workaround for the missing async plugin that the spec's frozen `pyproject.toml` forces.

### Future Improvements (Optional)
- If a later milestone adds many async tests, declaring `pytest-asyncio` in `pyproject.toml` would remove the `sync` decorator. That requires lifting the prohibition on editing `pyproject.toml`.
