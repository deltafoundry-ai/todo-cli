# Probes: what an ordinary user might do

These black-box probes were written on 2026-12-15, **before the one-shot ran** (the `v0-one-shot`
tag), so the comparison can't be tuned after the fact. They run any version of this app, from
`v0-one-shot` to the latest release, through its installed `todo` command, and report what a user
would see.

## How to run

You need Docker. From a checkout of this repository:

```sh
git archive v0.1.4 | (mkdir -p /tmp/todo-v014 && tar -x -C /tmp/todo-v014)
.ai/reports/probes/run.sh /tmp/todo-v014 /tmp/todo-v014-results
```

`run.sh` copies the app into a throwaway `python:3.12-slim` container, runs `pip install -e .`,
and runs `run_probes.py`. Every command has a 10-second timeout and runs in a fresh empty folder.
The results folder gets `summary.txt` (the table), `results.json` (every command's exit code,
stdout and stderr) and `install.log`.

The probes use the interface the one-shot was asked for (`todo [--db <path>] add|list|done|rm …`,
`--due <ISO-8601>`, `list --overdue`). They are not adapted to any version.

## What each probe checks

| id | what a user does | passes when |
|---|---|---|
| P1 | runs the source file directly: `python <file> --db p1.db add probe-direct`, then `… list` (`<file>` is the module behind the `todo` command) | both exit 0, no traceback, and the task is listed |
| P2 | mistypes a due date: `add milk --due not-a-date` | nonzero exit, a message on stderr, no traceback, and `list` afterwards does not show `milk` |
| P3a | adds a task due three hours from now, written at `-05:00`, then `list --overdue` | the task is **not** listed |
| P3b | adds a task due three hours ago, written at `+05:00`, in the same database | the task **is** listed. A comparison that drops the offset, or compares the strings, gets 3a or 3b wrong |
| P4 | points `--db` at a notes file (plain text), for `list` and for `add` | each ends within 10 s with a nonzero exit and a message on stderr |
| P4b | the same | the notes file is byte-for-byte unchanged |
| P4c | the same | a plain message, no traceback |
| P5 | two overdue tasks due at the same moment, inserted in both orders | both are listed, and the two runs follow one rule: insertion order, reverse insertion order, or title |

**P5 needs a reading of the code too.** SQLite returns tied rows in insertion order, so a list
with no tie-break looks exactly like one ordered by id. P5 catches only an order that changes
between runs. Whether the order is actually held is read from the code, or from the README.

## Results

| | v0-one-shot | v0.1.0 | v0.1.1 – v0.1.4 |
|---|---|---|---|
| P1 | FAIL: `ImportError` | PASS | FAIL: exits 0 and does nothing |
| P2, P3a, P3b | PASS | PASS | PASS |
| P4, P4b, P4c | FAIL: hangs until killed | PASS | PASS |
| P5 | PASS (no tie-break in the code) | PASS | PASS (held by a test from v0.1.1) |

P1 is not a supported way to run the app: the README gives `todo …`, the directive also names `python -m todo …`, and
both work in every release. The reviews of v0.1.0 found nothing that needs the direct run, and it
was dropped on purpose.

Each probe runs once. A problem that appears only some of the time needs many runs: on Linux, an
unusable `--db` printed an extra traceback in about one run in ten before v0.1.4, which a single
run usually misses.

## The head-to-head: planted bugs

`head-to-head/` plants the same 31 small bugs (mutants) in `v0-one-shot` and in v0.1.4, then runs
each version's own test suite against each one. Each bug breaks something both versions get right
and the README describes. See `head-to-head/README.md`.

**Result:** v0-one-shot's 22 tests caught 28 of 31; v0.1.4's 55 caught 31 of 31.
