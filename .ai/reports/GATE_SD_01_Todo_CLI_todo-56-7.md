# Gate report — SD-01 Todo CLI, todo-56-7

**Build:** `todo-56-7` at `4d8e8c2` (milestone 2). Planned from SD-01 at `fc0536c`, then
hand-edited to `239d476` (`e208603`).
**Gate:** contract §7.2 at `239d476`, 8 steps, none needing the Operator. §7.2 is as `7433311` left
it: step 8 reads the files as bytes (AR3-5).
**Script:** `scripts/verify_sd_01_todo_cli.py`, written fresh for this build from §7.2, and committed
in the build at `1fea6d6` (sha256 `d0089ec6…9c0e5fa1`).
- It uses the standard library only.
- §4.1's two blocks and §4.4's example table were lifted from the contract by a generator, not
  retyped.
- It runs the build through its own `.venv/`, gives every subprocess `/dev/null` and a timeout, and
  changes no application code or test.

**Run:** `deltactl gate run --build todo-56-7 --directive SD_01_Todo_CLI`, 2026-12-16 17:28:27 UTC.
Attempt 1, exit 0, 2.5 s. The log is `.ai/reports/gate_runs/verify_sd_01_todo_cli_20261216T172827Z.log`
in the build.
**Span:**
- preflight: 0 FAIL, 0 STOP;
- the console's layout check had nothing to check (SD-01 declares no §8.1);
- the carried check had none (not a seeded build);
- cleanup removed nothing and left the build clean (`e1e136d`).

**The script can fail:**
- **Against a clone of this build with `pyproject.toml` in CRLF line endings,** step 8's first-commit
  row fails and every other row passes. This is the AR3-5 drift, which the text comparison of
  todo-56-6's script accepted.
- **Against a clone of this repository (the promoted `todo-56-6`),** both of step 8's
  `pyproject.toml` rows fail: this repository's first commit holds the one-shot's file. Every other
  row passes. B1, the due-time margin, is guarded by §7.1 #26 and #33, not by a gate step.

| step | check | detail | result |
|---|---|---|---|
| 1 | the suite passes | `.venv/bin/pytest -v`: exit 0; summary `51 passed in 0.31s` | PASS |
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
| 4 | `todo add x --due tomorrow` | exit 2 (want 2); stderr "usage: todo add [-h] [--due DATETIME] title\ntodo add: error: argument --due: invalid ISO-8601 datetime: 'tomorrow' (example: 2030-01-31T17:00 or 2030-01-31T17:0…" | PASS |
| 4 | `todo` with no arguments | exit 2 (want 2); stderr 'usage: todo [-h] [--db PATH] COMMAND ...\ntodo: error: the following arguments are required: COMMAND\n' | PASS |
| 4 | `todo --db nope/x.db list` | exit 1 (want 1); stderr "todo: error: cannot use database 'nope/x.db': unable to open database file\n" | PASS |
| 4 | `todo done 99999999999999999999` | exit 1 (want 1); stderr 'todo: error: no task with id 99999999999999999999\n' | PASS |
| 5 | `python -m todo --db <tmp>/m.db add hi` | exit 0; stdout 'Added task 1: hi\n' | PASS |
| 6 | the version | exit 0; prints 'True\n' | PASS |
| 7 | the package's modules | `*.py` files ['__init__.py', '__main__.py', 'cli.py', 'models.py', 'storage.py']; other subdirectories none | PASS |
| 8 | `pyproject.toml` equals its copy in the build's first commit | first commit `678c2b1`; byte-identical, version included | PASS |
| 8 | that copy equals §4.1's block except its version line | byte-identical; `version = "0.1.2"` | PASS |
| 8 | `src/todo/__init__.py` equals §4.1's block | byte-identical | PASS |

**Overall Result:** PASS
