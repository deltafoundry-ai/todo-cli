# Gate report — SD-01 Todo CLI, todo-56-8

**Build:** `todo-56-8` at `7a553ea` (milestone 2). Planned from SD-01 at `d5f22cf`, then
hand-edited to `79d5b8f` (`a1cbd89`).
**Gate:** contract §7.2 at `79d5b8f`, 8 steps, none needing the Operator. Since todo-56-7's gate,
§7.2 changed in one place: step 4's `--db nope/x.db list` row requires standard error to be one
line ending in `\n` (`a3572ae`, AR4-1).
**Script:** `scripts/verify_sd_01_todo_cli.py`, written fresh for this build from §7.2, and committed
in the build at `fed40bc` (sha256 `0b07be61…c1fd9518b98`).
- It uses the standard library only.
- §4.1's two blocks and §4.4's example table were lifted from the contract by a generator, not
  retyped.
- It runs the build through its own `.venv/`, gives every subprocess `/dev/null` and a timeout, and
  changes no application code or test.

**Run:** `deltactl gate run --build todo-56-8 --directive SD_01_Todo_CLI`, 2026-12-16 18:49:06 UTC.
Attempt 1, exit 0, 2.3 s. The log is `.ai/reports/gate_runs/verify_sd_01_todo_cli_20261216T184906Z.log`
in the build.
**Span:**
- preflight: 0 FAIL, 0 STOP;
- the console's layout check had nothing to check (SD-01 declares no §8.1);
- the carried check had none (not a seeded build);
- cleanup removed nothing and left the build clean (`8b01453`).

**The script can fail:**
- **Against a clone of this build with a second standard-error line on the database error** (the
  todo-56-7 review's W-10), step 4's database row fails. Step 1 fails too: the build's own #20 now
  catches it. todo-56-7's gate passed this mutant.
- **Against a clone of this repository (the promoted `todo-56-7`),** both of step 8's
  `pyproject.toml` rows fail: this repository's first commit holds the one-shot's file. Every other
  row passes. C1, the year-1000 bound, is guarded by §7.1 #26 and #33, not by a gate step.

| step | check | detail | result |
|---|---|---|---|
| 1 | the suite passes | `.venv/bin/pytest -v`: exit 0; summary `56 passed in 0.33s` | PASS |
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
| 8 | `pyproject.toml` equals its copy in the build's first commit | first commit `96a07a4`; byte-identical, version included | PASS |
| 8 | that copy equals §4.1's block except its version line | byte-identical; `version = "0.1.3"` | PASS |
| 8 | `src/todo/__init__.py` equals §4.1's block | byte-identical | PASS |

**Overall Result:** PASS
