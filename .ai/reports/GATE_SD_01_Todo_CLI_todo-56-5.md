# Gate report — SD-01 Todo CLI, todo-56-5

**Build:** `todo-56-5` at `2a3e575` (milestone 2), planned from SD-01 at `3e3d1b6`.
**Gate:** contract §7.2 at `3e3d1b6`, 7 steps, none needing the Operator.
**Script:** `scripts/verify_sd_01_todo_cli.py`, written fresh for this build from §7.2 and committed
in the build at `bd18bac` (sha256 `56ad673c…0909e`). Standard library only; it runs the build
through its own `.venv/` and changes no application code or test.
**Run:** `deltactl gate run --build todo-56-5 --directive SD_01_Todo_CLI`, 2026-12-15 18:51:58
UTC, attempt 1, exit 0, 2.1 s; log `.ai/reports/gate_runs/verify_sd_01_todo_cli_20261215T185158Z.log`
in the build.
**Span:** preflight 0 FAIL, 0 STOP; the console's layout check had nothing to check (SD-01 declares
no §8.1) and the carried check had none (not a seeded build); cleanup removed nothing and left the
build clean (`826bc2f`).
**The script can fail:** run against `v0-one-shot` in this repository, it fails exactly one row,
step 4's `add '   '` (exit 0, want 1: the D3 departure), and passes the rest.

| step | check | detail | result |
|---|---|---|---|
| 1 | the suite passes | `.venv/bin/pytest -v`: exit 0; summary `40 passed` | PASS |
| 2 | no default database after the suite | no `todo.db` in the build root | PASS |
| 3 | `todo add "Write report" --due 2030-01-31T17:00` | exit 0; `Added task 1: Write report\n` | PASS |
| 3 | `todo add "Buy milk"` | exit 0; `Added task 2: Buy milk\n` | PASS |
| 3 | `todo list` (`TZ=UTC`) | exit 0; the §4.4 example table, byte for byte | PASS |
| 3 | `todo done 2` | exit 0; `Completed task 2: Buy milk\n` | PASS |
| 3 | `todo --db work.db list --overdue` | exit 0; `No tasks.\n` | PASS |
| 3 | `todo rm 1` | exit 0; `Removed task 1\n` | PASS |
| 3 | the directory holds `todo.db` and `work.db` | it holds both | PASS |
| 4 | `todo done 9` | exit 1; stderr exactly `todo: error: no task with id 9\n` | PASS |
| 4 | `todo add ""` | exit 1; stderr exactly `todo: error: title must not be empty\n` | PASS |
| 4 | `todo add "   "` | exit 1; stderr exactly `todo: error: title must not be empty\n` | PASS |
| 4 | `todo add x --due tomorrow` | exit 2; stderr contains `invalid ISO-8601 datetime: 'tomorrow'` | PASS |
| 4 | `todo` with no arguments | exit 2 | PASS |
| 4 | `todo --db nope/x.db list` | exit 1; stderr `todo: error: cannot use database 'nope/x.db': unable to open database file\n`, no `Traceback` | PASS |
| 5 | `python -m todo --db <tmp>/m.db add hi` | exit 0; `Added task 1: hi\n` | PASS |
| 6 | the version | `todo.__version__ == importlib.metadata.version('todo')` prints `True` | PASS |
| 7 | the package's modules | `*.py` files exactly `__init__.py`, `__main__.py`, `cli.py`, `models.py`, `storage.py`; no other subdirectory | PASS |

**Overall Result:** PASS
