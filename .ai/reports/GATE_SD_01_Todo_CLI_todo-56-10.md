# Gate report — SD-01 Todo CLI, todo-56-10

**Build:** `todo-56-10` at `55a70ea` (milestone 2). Planned from SD-01 at `cbf4423`, then
hand-edited to `861448a` (`cd45c74`).
**Gate:** contract §7.2 at `861448a`, 8 steps, none needing the Operator. Since todo-56-8's gate,
§7.2 changed in two places, both at `cbf4423`:
- step 4 adds the `--db notes.txt list` row: a file that is not a database, exit `1` within `10` s,
  one line (SD01-24);
- step 8 compares `src/todo/__main__.py` with §4.5's block, without its list indent (SD01-26).

**Script:** `scripts/verify_sd_01_todo_cli.py`, written fresh for this build from §7.2, and committed
in the build at `d43fd49` (sha256 `bf2f99b4…05664ad5f`).
- It uses the standard library only.
- The blocks of §4.1 and §4.5 and §4.4's example table were taken from the contract by a
  generator, not retyped.
- It runs the build through its own `.venv/`, gives every subprocess `/dev/null` and a timeout, and
  changes no application code or test.

**Run:** `deltactl gate run --build todo-56-10 --directive SD_01_Todo_CLI`, 2026-12-16 23:33:45 UTC.
Attempt 1, exit 0, 3.1 s. The log is `.ai/reports/gate_runs/verify_sd_01_todo_cli_20261216T233345Z.log`
in the build.
**Span:**
- preflight: 0 FAIL, 0 STOP;
- the console's layout check had nothing to check (SD-01 declares no §8.1);
- the carried check had none (not a seeded build);
- cleanup removed nothing and left the build clean (`d5c516e`).

**The script can fail:**
- **Against a clone of this build with two mutants,** it fails three rows and passes the other 21.
  The mutants are a handler that joins without closing, and a docstring added to `__main__.py`.
  - Step 1 times out at 600 s: the suite's process never exits.
  - Step 4's `notes.txt` row times out at 10 s.
  - Step 8's `__main__.py` row reports the difference.
- **Against a clone of this repository (the promoted `todo-56-8`),** both of step 8's
  `pyproject.toml` rows fail: this repository's first commit holds the one-shot's file. Every other
  row passes, the new `notes.txt` and `__main__.py` rows included. The promoted code closes on an
  init failure, and its `__main__.py` is §4.5's block.

**The suite:** 55 tests, against v0.1.3's 56. The gate requires only that it passes. The build
review compares the suites.

| step | check | detail | result |
|---|---|---|---|
| 1 | the suite passes | `.venv/bin/pytest -v`: exit 0; summary `55 passed in 1.56s` | PASS |
| 2 | the build root holds no `todo.db` after step 1 | absent | PASS |
| 3 | `todo add "Write report" --due 2030-01-31T17:00` | exit 0; stdout `'Added task 1: Write report\n'` | PASS |
| 3 | `todo add "Buy milk"` | exit 0; stdout `'Added task 2: Buy milk\n'` | PASS |
| 3 | `todo list` | exit 0; stdout `'ID  S  DUE               TITLE\n 1     2030-01-31 17:00  Write report\n 2     -                 Buy milk\n'` | PASS |
| 3 | `todo done 2` | exit 0; stdout `'Completed task 2: Buy milk\n'` | PASS |
| 3 | `todo --db work.db list --overdue` | exit 0; stdout `'No tasks.\n'` | PASS |
| 3 | `todo rm 1` | exit 0; stdout `'Removed task 1\n'` | PASS |
| 3 | the directory then holds `todo.db` and `work.db` | holds ['todo.db', 'work.db'] | PASS |
| 4 | `done 9` | exit 1; stderr `'todo: error: no task with id 9\n'` | PASS |
| 4 | `add ""` | exit 1; stderr `'todo: error: title must not be empty\n'` | PASS |
| 4 | `add "   "` | exit 1; stderr `'todo: error: title must not be empty\n'` | PASS |
| 4 | `add x --due tomorrow` | exit 2; stderr `"usage: todo add [-h] [--due DATETIME] title\ntodo add: error: argument --due: invalid ISO-8601 datetime: 'tomorrow' (example: 2030-01-31T17:00 or 2030-…"` | PASS |
| 4 | no arguments | exit 2; stderr `'usage: todo [-h] [--db PATH] COMMAND ...\ntodo: error: the following arguments are required: COMMAND\n'` | PASS |
| 4 | `--db nope/x.db list` | exit 1; stderr `"todo: error: cannot use database 'nope/x.db': unable to open database file\n"` | PASS |
| 4 | `--db notes.txt list` (`notes.txt` holds `not a database\n`), within 10 s | exit 1; stderr `"todo: error: cannot use database 'notes.txt': file is not a database\n"` | PASS |
| 4 | `done 99999999999999999999` | exit 1; stderr `'todo: error: no task with id 99999999999999999999\n'` | PASS |
| 5 | `python -m todo --db <tmp>/m.db add hi` | exit 0; stdout `'Added task 1: hi\n'` | PASS |
| 6 | `todo.__version__` equals the installed version | exit 0; stdout `'True\n'` | PASS |
| 7 | `src/todo/` holds exactly the five modules, no other subdirectory | modules ['__init__.py', '__main__.py', 'cli.py', 'models.py', 'storage.py']; other subdirectories [] | PASS |
| 8 | `pyproject.toml` equals its copy in the first commit | first commit `0ef4872`; byte-identical | PASS |
| 8 | that copy equals §4.1's block except its version line | byte-identical apart from the version line; `version = "0.1.4"` | PASS |
| 8 | `src/todo/__init__.py` equals §4.1's block | byte-identical | PASS |
| 8 | `src/todo/__main__.py` equals §4.5's block | byte-identical | PASS |

**Overall Result:** PASS
