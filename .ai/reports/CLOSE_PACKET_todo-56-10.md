# Close packet — todo-56-10

**Build:** `todo-56-10`, planned from SD-01 Todo CLI at `cbf4423` (`f540bf5`), then hand-edited to
`861448a` (`cd45c74`). Built in 2 milestones (`6286c60`, `55a70ea`).
**Gate:** `GATE_SD_01_Todo_CLI_todo-56-10.md`, **PASS**, all 24 rows.
**Reviews:**
- `AR_MODE1_PREREVIEW_todo-56-9.md`: 2 MED and 1 LOW, against the plan of `todo-56-9`, which
  was set aside unbuilt. All three were amended before `todo-56-10` was planned.
- `AR_MODE1_PREREVIEW_todo-56-10.md`: 1 LOW, amended before the build.
- `AR_MODE2_BUILDREVIEW_todo-56-10.md`: 1 LOW, against #16's test construction. Nothing is
  against the built behaviour.

**Declarations:** `DECLARATIONS_todo-56-10.md`.
**Amendments:** SD-01 at `cbf4423` (before the plan), `861448a` (before the build) and `8dee05c`
(this close). The Operator decided each one; the reasons are in `.architect.md` and the commits.
**Closed:** 2026-12-17, by the Project Architect.

## Operator-review pauses

None. The Foreman's state records none, neither retrospective requests one, and the build review
found no pause in the event log.

## Declarations and retrospective lines

| item | answer |
|---|---|
| M1 declaration: the join runs only if `connection._thread.is_alive()` | **declined**: `Connection.__await__` starts the thread before `_connect` runs. Every failure the handler sees therefore has a started thread, and the check skips only a join of a thread that has already ended |
| M1 future improvement: `pytest-asyncio` | **declined**: `pyproject.toml` is a fixed file, and the `sync` decorator runs every async test (as at every close since todo-56-5) |
| M2 future improvement: copy §7.1 into the milestone | **declined**: M2's 18 criteria carry #17 to #34, verbatim or restated without narrowing, and the build's tests cover each one |
| M2 process note: Phase 1 lacked §7.1's text | no action: the same point as the line above |

## Plan warnings (`PLAN_WARNINGS_todo-56-9.md`, `PLAN_WARNINGS_todo-56-10.md`)

None was logged for either plan. Of `todo-56-10`'s criteria, nine restate §7.1. Neither the
pre-review nor the build review found any of them narrower.

## Plan review of `todo-56-9` (`AR_MODE1_PREREVIEW_todo-56-9.md`)

| finding | answer |
|---|---|
| SD01-24 (MED) the init-failure join admits a build that hangs on a non-database file | **amended** `cbf4423`: §4.3 says close, then join, then re-raise, on any failure in the open, the schema or the commit. #16 gains the `bad.db` clause, and gate step 4 gains the `notes.txt` row. The build review killed P1-03, P1-04 and P1-05 with both |
| SD01-25 (MED) `aiosqlite>=0.19` admits versions without `Connection._thread` | **amended** `cbf4423`: `aiosqlite>=0.22` in §4.1 and in `pyproject.toml`. A new build took it, because a build keeps `pyproject.toml` from its first commit. Gate step 8 kills P1-10, and on Linux the install upgrades 0.21.0 |
| SD01-26 (LOW) `__main__.py` reached M2 only as a paraphrase | **amended** `cbf4423`: gate step 8 compares the file with §4.5's block, and the golden carries the five lines. Step 8 kills P1-09 |
| O-1 no guard that the join runs off the loop | **declined** `cbf4423`: no outcome outside the process changes. The build joins off the loop |
| O-2 the oracle's suite cannot guard C1 | no action: the promotion gains #16, as the review expected |

## Plan review of `todo-56-10` (`AR_MODE1_PREREVIEW_todo-56-10.md`)

| finding | answer |
|---|---|
| SD01-27 (LOW) the handler's exception class was unstated | **amended** `861448a`, and carried by `cd45c74`: §4.3 says `BaseException` included, and #16 gains the cancellation clause. The build review killed `except Exception` 5 of 5 (P1-06) |
| O-1 the blocking join | **declined** (as for todo-56-9's O-1). The build review confirmed that the build does not have it |
| O-2 a join on the init path that no outcome needs | **declined** `861448a`: §4.3 keeps one rule for all three failures |
| O-3 M2's fixture line names only `Etc/GMT-2` | **declined** `861448a`: #22 fails visibly if a coder applies the fixture there |
| O-4 the queue wrapper | no action: the build review read it and showed it load-bearing (P2-02) |

## Build review (`AR_MODE2_BUILDREVIEW_todo-56-10.md`)

| finding | answer |
|---|---|
| AR6-1 (LOW) #16's clauses share one process-wide thread check, so a worker one clause leaves fails the next | **amended** `8dee05c`: each clause asserts that every thread alive once `asyncio.run` has raised was already alive before it began. This change is in §7.1 #16 and in the golden. Prototyped on the build's tests: with no join, only clause 1 fails; with a join and no close, clauses 2 and 3 fail; the build's code passes. The tests change at the next build |
| O-1 (carried) the join's "off the loop" has no guard | **declined**, as at `cbf4423` |
| M1's `is_alive()` declaration | **declined** (above) |
| O-2 `storage.py` binds a logger and never uses it | **declined**: nothing observes it, and the coding persona's rule binds a logger only where a module logs |
| O-3 clause 3 cancels the schema, never the open | no action: recorded in `.architect.md` against a future change to the wrapper |
| O-4 Ctrl-C while waiting on a locked database | no action: same as v0.1.3, kind 3 |
| O-5 departures from the oracle where the contract is silent | no action: kind 3 |
| O-6 M2 ran the host's `python3` for its retrospective, and the §7.1 proposal | no action here: the first part concerns the framework's coding sessions, not this build's output. The proposal is declined above |
| 55 test cases against v0.1.3's 56 | no action: the suites parametrize differently (cli 29, models 11, storage 15, against 37, 7, 12). The build's suite covers §7.1's 34 REQUIRED tests. The differential drew 20 guards, and none was lost |

Nothing is deferred.

## Watch items

The build review closed SD01-24 to SD01-27, AR5-1 and AR5-2 by killed mutants. It also showed 0 of
200 extra traceback lines on Linux. None is carried forward. O-1 stays an observation.

## For the release

Against the release blockers:
- **The gate passed.**
- **No finding says the code breaks the contract.** AR6-1 concerns which test reports a failure.
- **Nothing is deferred.**
- **The README:** the build review read it against the build and found no claim contradicted.

So `todo-56-10` may be promoted and released as **v0.1.4** (`861448a`).

**Release notes for the Operator**, to use when publishing:

> **Fixed:** on Linux, `todo` with a `--db` path it cannot open no longer sometimes prints a thread
> traceback ("Event loop is closed") after its error line.
>
> **Changed:** `todo` now requires `aiosqlite` 0.22 or newer.
>
> **Known issues:**
> - On Linux with Python 3.11 to 3.13, a due time before year 1000 that v0.1.2 or earlier stored
>   makes `todo list` fail. Find its id with
>   `sqlite3 todo.db "SELECT id, due_at FROM tasks WHERE instr(due_at, '-') < 5"`, then remove it
>   with `todo rm <id>`.
> - A due time that v0.1.0 or v0.1.1 stored within a day of year 1 or year 9999 can still make
>   `todo list` fail in some time zones. Find its id with `TZ=UTC todo list`, then remove it with
>   `todo rm <id>`.

The amendment at `8dee05c` reaches the tests through the next build.
