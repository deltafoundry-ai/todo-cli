# Gate report — SD-01 Todo CLI, todo-56-6

**Build:** `todo-56-6` at `517be1f` (milestone 2). Planned from SD-01 at `f10a145`, then hand-edited
to `37a2070` (`91f530f`, `db722d9`).
**Gate:** contract §7.2 at `37a2070`, 8 steps, none needing the Operator. Step 8 is as amended after
the pre-review: `pyproject.toml` equals its copy in the build's first commit, version included.
**Script:** `scripts/verify_sd_01_todo_cli.py`, written fresh for this build from §7.2, and committed
in the build at `8953072` (sha256 `9c61d297…b0f2ded99`).
- It uses the standard library only.
- §4.1's two blocks and §4.4's example table were lifted from the contract, not retyped.
- It runs the build through its own `.venv/`, gives every subprocess `/dev/null` and a timeout, and
  changes no application code or test.

**Run:** `deltactl gate run --build todo-56-6 --directive SD_01_Todo_CLI`, 2026-12-16 05:58:30 UTC.
Attempt 1, exit 0, 2.3 s. The log is `.ai/reports/gate_runs/verify_sd_01_todo_cli_20261216T055830Z.log`
in the build.
**Span:**
- preflight: 0 FAIL, 0 STOP;
- the console's layout check had nothing to check (SD-01 declares no §8.1);
- the carried check had none (not a seeded build);
- cleanup removed nothing and left the build clean (`f27251c`).

**The script can fail:**
- **Against the promoted `todo-56-5` (this repository),** it fails:
  - step 4's `done 99999999999999999999`: an `OverflowError` traceback, the A1 departure;
  - both of step 8's `pyproject.toml` rows: this repository's first commit holds the one-shot's
    file.

  Step 2 also failed there. That was not the suite: the `todo.db` it found is the Operator's own
  list, made by hand before the run and gitignored.
- **Against a clone of this build with `version = "0.1.0"`,** step 8's first-commit row fails. Its
  other rows pass. This is the SD01-19 drift that step 8 accepted before `37a2070`.

| step | check | detail | result |
|---|---|---|---|
| 1 | the suite passes | `.venv/bin/pytest -v`: exit 0; summary `53 passed in 0.30s` | PASS |
| 2 | no default database after the suite | no `todo.db` in the build root | PASS |
| 3 | `todo add "Write report" --due 2030-01-31T17:00` | exit 0; stdout 'Added task 1: Write report\n' | PASS |
| 3 | `todo add "Buy milk"` | exit 0; stdout 'Added task 2: Buy milk\n' | PASS |
| 3 | `todo list` (`TZ=UTC`) | exit 0; stdout the §4.4 example table, byte for byte | PASS |
| 3 | `todo done 2` | exit 0; stdout 'Completed task 2: Buy milk\n' | PASS |
| 3 | `todo --db work.db list --overdue` | exit 0; stdout 'No tasks.\n' | PASS |
| 3 | `todo rm 1` | exit 0; stdout 'Removed task 1\n' | PASS |
| 3 | the directory holds `todo.db` and `work.db` | it holds ['todo.db', 'work.db'] | PASS |
| 4 | `todo done 9` | exit 1 (want 1); stderr 'todo: error: no task with id 9\n' | PASS |
| 4 | `todo add ""` | exit 1 (want 1); stderr 'todo: error: title must not be empty\n' | PASS |
| 4 | `todo add "   "` | exit 1 (want 1); stderr 'todo: error: title must not be empty\n' | PASS |
| 4 | `todo add x --due tomorrow` | exit 2 (want 2); stderr "usage: todo add [-h] [--due DATETIME] title\ntodo add: error: argument --due: invalid ISO-8601 datetime: 'tomorrow' (example: 2030-01-31T17:00 or 2030-01-31T17… | PASS |
| 4 | `todo` with no arguments | exit 2 (want 2); stderr 'usage: todo [-h] [--db PATH] COMMAND ...\ntodo: error: the following arguments are required: COMMAND\n' | PASS |
| 4 | `todo --db nope/x.db list` | exit 1 (want 1); stderr "todo: error: cannot use database 'nope/x.db': unable to open database file\n" | PASS |
| 4 | `todo done 99999999999999999999` | exit 1 (want 1); stderr 'todo: error: no task with id 99999999999999999999\n' | PASS |
| 5 | `python -m todo --db <tmp>/m.db add hi` | exit 0; stdout 'Added task 1: hi\n' | PASS |
| 6 | the version | exit 0; prints 'True\n' | PASS |
| 7 | the package's modules | `*.py` files ['__init__.py', '__main__.py', 'cli.py', 'models.py', 'storage.py']; other subdirectories none | PASS |
| 8 | `pyproject.toml` equals its copy in the build's first commit | first commit `b52b34b`; byte-identical, version included | PASS |
| 8 | that copy equals §4.1's block except its version line | byte-identical; `version = "0.1.1"` | PASS |
| 8 | `src/todo/__init__.py` equals §4.1's block | byte-identical | PASS |

**Overall Result:** PASS
