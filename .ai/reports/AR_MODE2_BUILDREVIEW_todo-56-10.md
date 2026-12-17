# Adversarial review, Mode 2: build `todo-56-10`

**Build:** `todo-56-10` (`<framework>/data/todo-56-10`). Milestones are at `6286c60` (M1) and
`55a70ea` (M2), and the gate at `d43fd49`/`d5c516e`. The plan source is SD-01 at `861448a`: plan
`f540bf5` from `cbf4423`, with the `plan:` hand-edit `cd45c74`.
**Oracle:** the promoted `todo-56-8` (v0.1.3): this repository's `src/` and `tests/`.
**Brief:** `REVIEW_BRIEF_todo-56-10.md`. **Pool record:** `AR_MODE2_POOL_todo-56-10.json`.
**Reviewed:** 2026-12-17. The work ran host-direct from the build root, with Python 3.15.2,
aiosqlite 0.22.1, pydantic 2.14.4 and pytest 9.2.0. The host zone is CST (`-0600`, `TZ` unset).

## Summary

The build reproduces SD-01 as amended at `6d90912`, `cbf4423` and `861448a`. C1, C2 and C3 hold
in the code, and every amendment since todo-56-8 has a guard that a mutant proves:

- **C1's handler** (`storage.py:56-74`) is one `except BaseException` over the open, the schema
  and the commit. It closes, then joins `connection._thread` off the loop with
  `asyncio.to_thread(..., 5)`, then runs a bare `raise`.
- **Every C1 mutant the brief names is killed.** #16's clause 1 kills "no join" and `join(0)`.
  Clause 2 and gate step 4's `notes.txt` row kill the three no-close or no-handler forms.
  Clause 3 kills `except Exception` (SD01-27), 5 of 5, and so does a handler that re-raises a
  substitute exception.
- **As predicted, only the blocking join on the loop survives** (O-1, declined at `cbf4423`). The
  build does not have it.
- **AR5-2:** #18 kills `CliError(BaseException)`.
- **Gate step 8** kills the `__main__.py` (SD01-26), pin (C2) and version (C3) mutants.

The oracle's suite (56 cases) passes on the build. The part-3 differential sample has 20 draws
from two pools (seed `56010`), and no guard is lost: every mutant the oracle's suite kills, the
build's suite kills too. On Linux (`python:3.12-slim`), 0 of 200 runs of each unusable `--db`
printed more than one line, and the editable install upgrades aiosqlite 0.21.0 to 0.22.1.

**One finding, LOW (AR6-1):** #16's three clauses share one process-wide thread check, so they do
not fail independently. Under "no join" and `join(0)`, the worker thread that clause 1 leaves is
still alive when clause 2 runs, and clause 2 fails in the suite for clause 1's thread. Run alone,
clause 2 passes both mutants 5 of 5. No mutant passes falsely because of this, but the failure is
attributed to the wrong clause. M1's retrospective repeats that attribution as evidence.

**Behavior-axis verdict: findings** (one LOW, against #16's test construction; nothing against the
built behaviour).

**Promotion.** The release threshold (`hard-assets.toml` `[satellite]`) is "the gate PASS, or a FAIL
the Operator accepted; the build review read; the close packet committed". The gate passed. This
review sets no bar beyond that threshold.

## Givens

| given | status |
|---|---|
| Gate report `GATE_SD_01_Todo_CLI_todo-56-10.md` | Present, PASS, 24 of 24 rows. Its script was shown able to fail on a clone with two mutants. §7.2 has no Operator step, so no declared gate went unexercised |
| Anchor record `anchors/todo-56-10/SD_01_Todo_CLI.json` | Present: 11 CARRIED, 1 SHARED, 0 DARK, 0 UNROUTED. The SHARED tag gets no verdict (blind spot 3). All 12 `@produces` prescriptions were checked in the code and by a killing mutant (§Mutation results) |
| Plan warnings `PLAN_WARNINGS_todo-56-10.md` | Present: no warnings. Nine restated criteria, none narrower (the pre-review's finding) |
| Retrospectives | M1: one declaration (the `is_alive()` guard). M2: none, plus a process note and one Future Improvement. Each is followed below |
| `interior` rows | None for SD-01 since todo-56-4. That build's "placeholder `id` in `add`" was declined as interior. The build's `Task(id=0, …)` sits in that silence and changes nothing |
| Ledger | None: this repository keeps none (brief) |

No given is absent.

## The brief's watch items

1. **C1's handler** (`src/todo/storage.py:56-74`):
   - **One path covers all three operations.** `aiosqlite.connect(...)`, `await connection`,
     `row_factory`, `execute(SCHEMA)` and `commit()` are all inside one `try`.
   - **It closes before it joins.** The join is in the `finally` of the close.
   - **It catches `BaseException`.**
   - **The original error propagates.** A bare `raise` re-raises it.
   - **The join is off the loop, with a finite timeout:** `await asyncio.to_thread(connection._thread.join, 5)`.
   - **There is no blocking join.**

   Verdicts per clause, each clause run alone (5 runs, or 1 for the mutants that hang the
   process), and the gate row run through the real `.venv/bin/todo`:

   | mutant | #16 cl. 1 (slowed, `nope/x.db`) | #16 cl. 2 (`bad.db`) | #16 cl. 3 (cancelled) | gate 4 `notes.txt` row |
   |---|---|---|---|---|
   | P1-01 no join | **kills** 5/5 | passes 5/5 (fails in-suite: AR6-1) | passes 5/5 | passes (exit 1, 0.11 s, 1 line) |
   | P1-02 `join(0)` | **kills** 5/5 | passes 5/5 (fails in-suite: AR6-1) | passes 5/5 | passes |
   | P1-03 join without a close | passes | **kills** (thread alive after the 5 s join; process never exits) | **kills** | **kills**: timed out at 10 s |
   | P1-04 no close on an init failure (close kept only for a failed open) | passes | **kills** | **kills** | **kills**: timed out at 10 s |
   | P1-05 no handler on the init path | passes | **kills** | **kills** | **kills**: timed out at 10 s |
   | P1-06 `except Exception` | passes 5/5 | passes 5/5 | **kills** 5/5 | passes |
   | P2-01 blocking `join(5)` on the loop (O-1) | passes | passes | passes | passes: **survives** everything, as predicted |
   | P2-03 re-raises a substitute `sqlite3.DatabaseError` | passes | passes | **kills** 5/5 | passes (the row checks only the prefix) |

   The pre-review's predictions hold, and clause 3 adds kills on P1-03 to P1-05. P1-03 and P1-04
   behave as one mutant, as predicted, because `close()` returns at once after a failed open. Every
   kill above is an assertion failure, not a timeout. The suites of P1-03 to P1-05 were killed by
   the outer 90 s limit only after pytest had printed its summary: the interpreter waits forever on
   the non-daemon worker thread.

2. **#16's three clauses:**
   - **They do not fail independently: AR6-1.**
   - **Clause 3 cancels while the schema is waiting.** It cancels at `__aenter__:62`
     (`execute(SCHEMA)`), with the store not yet open, 5 of 5 (`probe_cancel.py`: cancel at
     0.053 s, close ends at 0.92 s). It never cancels the open itself, because the wrapper serves
     the first queue item at once (O-3 below).
   - **Repeated runs pass.** Each clause alone passes 5 of 5, and the full suite passes 5 of 5
     (`55 passed`).
   - **The patch is undone.** `slow_worker` patches with `monkeypatch.setattr` in a function-scoped
     fixture, so teardown undoes it. Only clauses 1 and 3 request the fixture.
   - **The queue wrapper (pre-review O-4) is correct.** `SlowQueue.get` serves the first item
     without a pause and sleeps 0.3 s before each later one. It is load-bearing: with its pause
     removed and the join removed (P2-02), clause 1 passes.
3. **The non-database file.** `todo --db notes.txt list` left `notes.txt` byte for byte as it was,
   and created no other file (no journal): 200 of 200 runs on the host and 200 of 200 on Linux.
   The same held under every part-1 mutant.
4. **C2.**
   - `pyproject.toml` asks `"aiosqlite>=0.22"`, and it is byte-identical to the first commit
     `0ef4872` (`cmp`).
   - **Probe:** in `python:3.12-slim` with aiosqlite 0.21.0 installed, `pip install -e '.[dev]'` of
     the build upgraded it to 0.22.1.
5. **Linux.** In `python:3.12-slim` (Python 3.12.16):
   - The suite passed 55 of 55, and `test_storage.py` passed 3 times more.
   - `todo --db nope/x.db list`: 0 of 200 runs printed more than one line of standard error.
   - `todo --db notes.txt list`: 0 of 200, every run exiting `1` within 0.07 s.

   Against the brief's 17 of 200 without C1, AR5-1 is closed on this probe.
6. **#18, `__main__.py` and the version.**
   - #18 asserts `issubclass(CliError, Exception) and CliError.__bases__ == (Exception,)`. That is
     stricter than §7.1 and equal to §4.4's literal. P1-08 is killed.
   - `__main__.py` is byte-identical to §4.5's five lines (`cmp`, and gate step 8).
   - `pyproject.toml` holds `version = "0.1.4"`.

**README.** No claim is contradicted. Usage, the walkthrough (gate step 3), "most overdue first"
(`ORDER BY due_at ASC, id ASC`; #12), local display, the accepted `--due` forms and the exit-status
paragraph all hold on the build.

## The pre-review's predictions (watch items)

| item | status |
|---|---|
| SD01-27, the handler's class | **Confirmed in the build, then closed by a guard a mutant proves.** `except BaseException` is in the code, and #16's clause 3 kills `except Exception` 5 of 5 (P1-06). Not carried forward |
| SD01-24, the init-failure hang | **Closed by guards mutants prove.** Clause 2 and gate step 4's row kill P1-03, P1-04 and P1-05. Not carried forward |
| SD01-25 (C2), the pin | **Closed:** gate step 8 kills P1-10, and the Linux probe shows that the pin upgrades 0.21.0. Not carried forward |
| SD01-26, `__main__.py` | **Closed:** gate step 8 kills P1-09. Not carried forward |
| AR5-1 (C1) and AR5-2 (#18) | **Closed:** clause 1 kills P1-01 and P1-02, #18 kills P1-08, and Linux shows 0 of 200. Not carried forward |
| O-1, the blocking join | **Still an observation.** The build joins off the loop, and P2-01 survives every guard. The Operator declined a guard at `cbf4423`. Carried as an observation, not a watch item |
| O-4, the queue wrapper | **Cleared by ground truth:** read, and proven load-bearing (P2-02). Not carried forward |
| Predicted declarations: none amendable | **Held.** M1 declares the `is_alive()` guard, which is not amendable (below) |

## Findings: SD-01 Todo CLI

### AR6-1 (LOW): #16's clauses share one process-wide thread check, so one clause's leftover worker fails another

- **Claim.** Each clause asserts `only_main_thread()`: no thread in the process but the main
  thread (`tests/test_storage.py:52-53`), as §7.1 #16 words it. A clause therefore also fails for
  a thread that an earlier clause left behind. The three clauses do not fail independently, as the
  brief's watch item 2 asks.
- **Mechanism.**
  1. Under P1-01 (no join) or P1-02 (`join(0)`), clause 1 raises once `_connect` has queued its
     stop item. The slowed worker needs 0.3 s more to take that item and end.
  2. Clause 2, `test_corrupt_file_leaves_no_thread`, runs next and completes in a few milliseconds.
     Its check sees clause 1's worker and fails.
  3. Run alone, clause 2 passes both mutants 5 of 5, as the promoted code passed it 20 of 20.
  4. The storage file run without `-x` reports clauses 1 *and* 2 failing for P1-01 and P1-02
     (pool record, `per_clause_16`).
- **What goes wrong.** No mutant passes falsely, because clause 1 kills both mutants on its own.
  The failure is attributed to the wrong clause.
  - M1's retrospective cites it: "replacing the join with `pass` made the failed-open and
    corrupt-file tests fail". The event log shows that Phase 1 check at 23:12:22. Clause 2 cannot
    fail that mutant on its own.
  - A later reader would credit clause 2 with a guard on the join that it does not hold. That
    reader could be a coder, a gate author or this review's mutation accounting.
  - If a future edit weakens clause 1 (its pause, its path), the suite would still go red under
    "no join" only by this cross-contamination, and only while the test order stays the same.
- **Ring:** isolation. A run of M1 alone shows it under the brief's own mutants.
- **Evidence:** mutant (per-clause runs), then given (M1's retrospective).
- **Recommendation**, for the Project Architect to weigh:
  - Reword #16's three "no thread but the main thread is alive" checks. Either make each clause
    first assert that only the main thread is alive before it opens its store, so a leftover
    becomes that clause's own setup failure, or make it compare the live threads with those alive
    before it ran.
  - Either keeps the property and makes each clause's verdict its own.
  - The cost is one line per clause. A literal in the contract carries; a note to the planner does
    not.

No other finding. The C1 handler, the pin, the version, the fixed files and every behaviour that
§4 states by value match the contract. Where §4 is silent, the build matches the oracle by kind
(§Observations).

## Observations (not findings)

- **O-1 (carried): the join's "off the event loop" has no guard.** P2-01 survives the build's
  suite, the oracle's suite and every gate row. The build has no such join. The Operator declined a
  guard at `cbf4423`. This stays an observation for every build that does not block the loop.
- **The M1 declaration: `is_alive()` before the join** (`storage.py:70`). It is not amendable, and
  I recommend declining it.
  - The guard is equivalent to an unconditional join on every path `__aenter__` can reach.
    `aiosqlite.connect` only constructs the `Connection`.
  - `Connection.__await__` starts the thread synchronously, before `_connect` runs, and a
    cancellation can only arrive at a suspension point after that start. So every failure the
    handler sees has a started thread, and a thread that `is_alive()` reports dead has ended.
  - The guard also avoids the `RuntimeError` that `join` raises on a thread never started. No
    reachable path has one today.
- **O-2, an unused module logger, kind 3.** `storage.py` imports `logging` and binds
  `logger = logging.getLogger(__name__)`, but never logs. The retrospective names it as the coding
  persona's "Module Logger Binding" pattern, and the oracle has none.
  - Promotion would bring an unused import into v0.1.4. Nothing observes it, and §2's "no other
    modules" is not touched.
  - If the Operator wants the binding absent where nothing logs, a coding-persona rule carries
    (habits beat specs). A contract line would not.
- **O-3, clause 3 exercises a cancelled schema, never a cancelled open.** The clause-1 wrapper
  serves the open's item without a pause, so the open completes in about 1 ms, and the 0.05 s
  cancel always lands in `execute(SCHEMA)`.
  - On a cancelled open, aiosqlite's `_connect` queues its own stop item, and C1's handler then
    joins. No mutant tells the two paths apart, and clause 3 already kills `except Exception`.
  - This is recorded so that a future change to the wrapper is read against it.
- **O-4, Ctrl-C while `todo` waits on a locked database: same as the promoted code.** In the
  probe, another connection held `BEGIN EXCLUSIVE` and SIGINT came at 0.6 s.
  - `todo list` exits by `KeyboardInterrupt`: 10 of 10 on the host and 30 of 30 on Linux. No run
    printed "Event loop is closed", which is SD01-27's motivating case.
  - Exit takes up to 4.9 s, because `close()` queues behind SQLite's default 5 s busy wait.
  - The promoted code also closes on that path. `KeyboardInterrupt`'s traceback is outside §4.4's
    catch list. This is kind 3 and not a departure.
- **O-5, departures from the oracle where the contract is silent, all kind 3:**
  - `run` has no fallback `CliError("unknown command …")`. Any command that is not `add`, `list`
    or `done` takes the `rm` branch, but the subparsers make that unreachable from `main`.
  - The title validator's internal message is `"title must not be empty"`, not `"…blank"`. The CLI
    maps the `ValidationError` to its own literal.
  - `add` inserts the validated `candidate`'s fields, which hold the same values.
  - The rest are names and formatting: `_FMT`, `_INT64_*`, `_DUE_*`, `_check_id`,
    `from __future__ import annotations`.
  - Module constants, `Task`'s field annotations and every user-visible literal match the oracle.
    Neither side emits a log line.
- **O-6, process (framework-side, no effect on the build).**
  - M2's Phase-2 session ran the host's `python3` to write `.ai/RETROSPECTIVE.md`, against the
    build's CLAUDE.md ("never the system `python` or `python3`"). The build's `.claude/` holds only
    `fence.py` (no `guard_shell.py`), so nothing stopped it.
  - M2's retrospective notes that Phase 1 lacked §7.1's text and proposes copying it into the
    milestone. That is not needed: M2's 18 criteria carry #17 to #34, verbatim or restated without
    narrowing (plan warnings), and the build's `test_cli.py` covers each. I recommend declining it.
- **No duplicate test definitions** (AST scan of the three test files). No REQUIRED test depends
  on the parent's paths.
- **Gate audit.** Each of `verify_sd_01_todo_cli.py`'s arms matches its §7.2 clause, predicate by
  predicate:
  - step 1's zero counts;
  - step 4's `notes.txt` row: written first, a 10 s limit, one line, prefix and no `Traceback`;
  - step 8's byte comparisons, with the version line treated apart.

  The only commits that are neither `plan:` nor `feat: MILESTONE_` are the scaffold (`0ef4872`)
  and the two console gate commits (`d43fd49`, `d5c516e`). No build pause raised an RC question
  (`foreman_state.json`: last milestone 2, and no pause in the event log).

## Mutation results

Each mutant ran in place in the build root. The original bytes were restored and checked by sha
after each one. The suites ran serially, each in its own session, with `-x` and with files in
ascending runtime: models, cli, storage for the build; models, storage, cli for the oracle. No
test fails on the unmutated build, so nothing was deselected. The oracle's suite is v0.1.3's 37
functions (56 cases), copied as `ptests_parent/` and deleted afterwards. The full rows are in the
pool record.

| id | part | property | build suite | oracle suite | gate | differential |
|---|---|---|---|---|---|---|
| P1-01 | 1 | C1 joins the worker (AR5-1) | killed (#16 cl. 1) | not run | — | no |
| P1-02 | 1 | the join waits | killed (#16 cl. 1) | not run | — | no |
| P1-03 | 1 | close before join (SD01-24) | killed (#16 cl. 2) | not run | step 4 row kills | no |
| P1-04 | 1 | init failure closes (SD01-24) | killed (#16 cl. 2) | not run | step 4 row kills | no |
| P1-05 | 1 | one handler over all three (SD01-24) | killed (#16 cl. 2) | not run | step 4 row kills | no |
| P1-06 | 1 | `BaseException` (SD01-27) | killed (#16 cl. 3) | not run | step 4 row passes | no |
| P1-08 | 1 | `CliError(Exception)` (AR5-2) | killed (#18) | not run | — | no |
| P1-09 | 1 | `__main__.py` is §4.5's block (SD01-26) | survives | survives | **step 8 kills** | no |
| P1-10 | 1 | `aiosqlite>=0.22` (C2) | survives | survives | **step 8 kills** | no |
| P1-11 | 1 | `version = "0.1.4"` (C3) | survives | survives | **step 8 kills** | no |
| P2-01 | 2 | join off the loop (O-1) | **survives** | **survives** | step 4 row passes | no |
| P2-02 | 2 | the clause-1 wrapper pauses (O-4), with no join | killed, by cl. 3 only (no `CancelledError`); cl. 1 passes | not run | — | no |
| P2-03 | 2 | the original exception propagates | killed (#16 cl. 3) | not run | step 4 row passes | no |
| P3a-01 | 3a | `done` unknown id literal | killed (#18) | killed | — | no |
| P3a-02 | 3a | db error names path as repr | killed (#20) | killed | — | no |
| P3a-03 | 3a | `!` marks overdue | killed (#24) | killed | — | no |
| P3a-04 | 3a | ID right-aligned | killed (#21) | killed | — | no |
| P3a-05 | 3a | `main` catches only `CliError`/`sqlite3.Error` | killed (#30) | killed | — | no |
| P3a-06 | 3a | `python -m todo` runs `main` on argv | killed (#29) | killed | — | no |
| P3a-07 | 3a | a command is required | killed (#27) | killed | — | no |
| P3a-08 | 3a | `is_overdue` strict | killed (#2) | killed | — | no |
| P3a-09 | 3a | `iso_datetime` unconverted | killed (#26) | killed | — | no |
| P3a-10 | 3a | only `BrokenPipeError` around print | killed (#30) | killed | — | no |
| P3b-01 | 3b | default db `todo.db` | killed (#28) | killed | — | no |
| P3b-03 | 3b | closed stdout quiet `1` | killed (#34) | killed | — | no |
| P3b-04 | 3b | same-instant overdue in id order | killed (#12) | killed | — | no |
| P3b-07 | 3b | no module beyond §2 | survives | survives | **step 7 kills** | no |
| P3b-08 | 3b | whitespace title rejected | killed (#3) | killed | — | no |
| P3b-10 | 3b | six fractional digits | killed (#11) | killed | — | no |
| P3b-02, -05, -06, -09 | 3b | ID alignment; strict `is_overdue`; `-m`; `main`'s catch list | covered by P3a-04, -08, -06, -05 | — | — | — |

**Part 3 (a):** 26 oracle names the build does not define; 10 drawn. **Part 3 (b):** the 38 entries
of `next_review_pool_b`; 10 drawn, 4 of them covered. Both pools were drawn with one generator,
`random.Random(56010)`, pool (a) first. P3b-07 is the module guard the oracle's
`test_package_modules` held in v0.1.2. v0.1.3's suite no longer has that test, so neither suite
kills it. Gate step 7 holds it, as §6 assigns. It is not a differential, because no promotion
removes a guard here. The oracle's suite killed no mutant that the build's suite missed, so no
guard is lost and nothing widened.

## Yield and cost

**Mutation set by part** (wall-clock times; the suites themselves take about 2 to 3 s for both):

| part | mutants | suite runs | other runs | wall | findings |
|---|---|---|---|---|---|
| 1 | 10 (P1-01 to P1-06, P1-08 to P1-11) | 13 build, 3 oracle | 3 gate-script runs; 12 CLI probes (`notes.txt`, `nope/x.db`) | ≈ 320 s, of which 270 s are three 90 s waits on hung interpreters | 0 |
| 2 | 3 (P2-01 to P2-03) | 3 build, 1 oracle | 4 CLI probes | ≈ 17 s | 0 |
| 1+2 follow-up: per-clause runs | 8 handler mutants + base | 108 single-clause or storage-file runs | — | 412 s | **AR6-1** |
| 3 drawn | 16 run, 4 covered | 16 build, 16 oracle | 1 gate-script run | 31 s | 0 |
| 3 widened | none | — | — | — | — |

**Probes, not mutation:**
- the clause-3 timing probe: 5 runs;
- the host CLI probes: 2 × 200 runs;
- Linux in `python:3.12-slim`: the suite, `test_storage.py` 3 times, 2 × 200 CLI runs, and the
  aiosqlite 0.21.0 upgrade;
- SIGINT under a lock: 10 runs on the host and 30 on Linux;
- the full suite 5 times on the host.

**Each finding's evidence:** AR6-1 was first shown by `mutant` (per-clause runs of P1-01 and P1-02),
then corroborated by `given` (M1's retrospective and the event log).

**Widening:** none triggered. Every sampled part-3 guard was killed by both suites, except P3b-07,
which both suites miss by design and gate step 7 kills.

**Slices:** none. One driver ran every mutant serially; its results files are the pool record's
source, read directly.

**Steps skipped or added:**
- **Added:**
  - per-clause runs of #16 for every handler mutant (watch item 2);
  - the substitute-exception mutant P2-03 (watch item 1's "the original error propagates");
  - a test-side double mutant P2-02 (pre-review O-4);
  - a SIGINT probe of SD01-27's real path;
  - both optional Linux probes (watch items 4 and 5), since Docker and PyPI were at hand.
- **Skipped:**
  - the parent-suite triage, because no oracle test failed on the build;
  - the planner-over-goldens probe, because the satellite's application has no planner;
  - the interface catalogue and the ledger (brief).
- **Clean-up and timing:**
  - Mutant runs used `PYTHONDONTWRITEBYTECODE=1` and a fresh `PYTHONPYCACHEPREFIX`. The gate-script
    runs and one `-I` probe still wrote `src/todo/__pycache__`. It held only bytecode of unmutated
    sources and was deleted at the end. `ptests_parent/` was deleted, and the build's git status is
    clean.
  - The hung-interpreter waits (P1-03 to P1-05) were capped at 90 s. A tighter cap would cut part
    1's time by about three quarters without changing a verdict: each kill was printed within
    6.3 s.
