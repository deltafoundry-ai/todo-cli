# Adversarial Review, Mode 1 (pre-build): todo-56-9

**Build:** `todo-56-9`, the fifth build of `todo` to run, to be released as v0.1.4. It implements
SD-01 Todo CLI as amended at `6d90912`. It was planned at satellite commit `35d1083` (plan commit
`f0d2374`). There is no hand edit, so the plan source is `35d1083`. 2 milestones.

**Read:**
- the brief `REVIEW_BRIEF_todo-56-9.md` and `PLAN_WARNINGS_todo-56-9.md`;
- SD-01's contract and golden, the diff of `6d90912`, and the last entry of `.architect.md`;
- `CLOSE_PACKET_todo-56-8.md` and `AR_MODE1_PREREVIEW_todo-56-8.md`;
- the build's `MILESTONE_1.md`, `MILESTONE_2.md`, `MILESTONE_PLAN_SD_01_Todo_CLI.md`,
  `.ai/synthesis/INDEX.md`, and the two milestone prompts (searched, not read whole);
- todo-56-8's as-built `MILESTONE_1.md` (`.ai/reports/builds/todo-56-8/`), diffed against this
  plan's synthesized part;
- the oracle (`todo-56-8`): this repository's `src/todo/storage.py`, `__main__.py` and `tests/`;
- `aiosqlite/core.py` as installed in the build's `.venv` (0.22.1), and the `core.py` of aiosqlite
  0.19.0, 0.20.0, 0.21.0 and 0.22.0, from their PyPI wheels;
- this repository's `README.md` and `hard-assets.toml`; the build tree's `pyproject.toml`, git log
  and `.ai/source_root`.

**Probes** ran host-direct with the build's `.venv/bin/python` (Python 3.15.2), with standard input
from `/dev/null` and a `timeout` on every run. No code of the build exists yet, so each probe ran on
a **scratch copy of the oracle** (`src/todo/` of todo-56-8) with `storage.py` changed to one variant
of C1, and with `PYTHONPATH` pointing at that copy. The variants:

| variant | `__aenter__` |
|---|---|
| C | the oracle, unchanged: `await aiosqlite.connect(...)`, then close on an init failure; no join |
| A | §4.3 as stated: `conn = aiosqlite.connect(...)`; on a failed `await conn`, `await asyncio.to_thread(conn._thread.join, 5)` and re-raise; on an init failure, the oracle's `await conn.close()`, then the same join, and re-raise |
| B | M1 line 81 read literally: one handler over the open **and** the init, which joins and re-raises, with no close |
| D | A's open handling, with no handler at all around the init |
| J0 | A with `join, 0` |
| BL | A with a blocking `conn._thread.join(5)` on the loop |

The scripts are in the session scratchpad (`proto/<variant>/`, `probe_16.py`, `probe_init.py`).
- `probe_16.py` is §7.1 #16's forced-race clause written from the contract: the worker's queue
  wrapped so that `get` sleeps `0.3` s before each item after the first, then `asyncio.run` of
  `async with TaskStore(<tmp>/nope/x.db)`, then a check that only the main thread is alive.
- `probe_init.py` runs `main(["--db", path, "list"])` in-process, then reports the return value,
  the time taken, standard error and the threads left alive. It was run on `nope/x.db` and on
  `notadb.db`, a file of 7,400 bytes of text that is not a SQLite database.

These are prototypes for prediction, not Mode-2 mutants: none ran against the build.

Nothing in the build or in this repository was changed apart from this report.

## Summary

The plan carries SD-01 as amended. Both parts of `6d90912` reach it: the C1 rule (M1 line 81, the
carried must-carry and AC16 verbatim) and #18's `CliError` subclass clause (M2 AC2 and its carried
must-carry). §7.1's 34 tests are M1's and M2's acceptance criteria. 31 are verbatim, and the three
restatements (#1, #22 and #23) do not narrow anything. `pyproject.toml` holds `0.1.4`. It is
byte-identical to the build's first commit, to this repository's copy, and to §4.1 apart from the
version line.

There are three findings, two MED and one LOW. Both MEDs concern C1, and a probe confirmed each one.

- **SD01-24 (MED): M1's widened rule, read as written, admits a build that hangs forever on a file
  that is not a database.** No REQUIRED test or gate step can tell it apart from a correct build.
  M1 line 81 extends C1's join to a failure "opening the connection **or initializing**". It does
  not say to close the connection first on the init path, and the coder cannot see the oracle,
  which does close it. Variant B is one handler that joins without a close. It passes #16 3/3 and
  #20's path. On `notadb.db` it waits the full 5 s join, leaves the worker thread alive, and the
  process never exits: 3/3 runs were killed at the timeout, with one line of standard error. §7.1
  has no test that fails during initialization.
- **SD01-25 (MED): §4.1's `aiosqlite>=0.19` admits versions in which §4.3's
  `connection._thread` does not exist.** In aiosqlite 0.19.0, 0.20.0 and 0.21.0, `Connection`
  subclasses `Thread` and has no `_thread`, by their wheels. `_thread` first appears in 0.22.0. With
  0.19.0 or 0.21.0, variant A turns `todo --db nope/x.db list` into a 39-line chained traceback
  that ends in `AttributeError: 'Connection' object has no attribute '_thread'`, on every run and
  every host. The oracle gives one line there. The Operator's accepted cost reasoned only about a
  *later* release renaming the internals.
- **SD01-26 (LOW): M2 paraphrases §4.5's exact `__main__.py`, and no gate step compares its
  bytes.** In todo-56-8's M2 the block was verbatim.

**Behavior-axis verdict (predictive): findings.** 2 MED and 1 LOW, none of them blocking a build by
itself. SD01-24 and SD01-25 are cheapest to fix before the build: each needs a contract edit and a
re-plan (SD01-25 also needs a new first commit). Otherwise they become Mode-2 findings, and SD01-24
then rests on a probe, because no mutant of a REQUIRED test can show it.

## The plan's warnings

### Do the restated criteria narrow §7.1?

**No.** I re-ran the comparison by script, after collapsing whitespace. It agrees with the record:
31 verbatim and three restated.

| §7.1 | where | restatement | narrows? |
|---|---|---|---|
| #1 | M1 AC1 | adds "(`Etc/GMT-2`)" after "the fixed zone" | no. That is §5.3's fixed zone |
| #22 | M2 AC6 | "set via §5.3 fixture" for "set as §5.3 sets the fixed zone"; "the Contract §4.4 example table" for "§4.4's example table" | no. AC6 opens "In the zone `UTC`", so the fixture's form with `UTC` is the only reading. The table is not in M2's synthesized text, but the carried text (M2 line 184) quotes it as a string literal, which is byte-identical to §4.4's block |
| #23 | M2 AC7 | adds "(`Etc/GMT-2`)" | no |

### Do I agree with accepting M1's widening?

**In part.** It contradicts nothing in §4.3. The record's reasoning holds for the form it assumes,
which is close, then join. By probe, variant A on `notadb.db` returns `1` in 0.00 s with one line,
and leaves no thread. The join after `close()` waits for a thread that is already ending.

**But I would not accept it unguarded.** The record's reasoning rests on the oracle's
`await conn.close()`, and nothing in the plan puts that close on the init path:
- M1 line 81 names the join and not the close. Line 82 puts the close in `__aexit__`, which does
  not run when `__aenter__` raises.
- The carried text, which "governs" where the two differ, covers only a failed open. That puts the
  init path back in the contract's silence.
- The coder cannot read the oracle: the fence blocks the source checkout.
- No REQUIRED test fails during initialization. #16 and #20 both use `nope/x.db`, which fails in
  `sqlite3.connect`, and so does gate step 4.

So the literal reading (variant B) is green everywhere, and it hangs. That is SD01-24.

## Answers to the brief's watch items (predictive)

1. **C1's join.** M1 line 81 gives the contract's example `await asyncio.to_thread(connection._thread.join, 5)`,
   which is off the loop and has a finite timeout. Neither M1 nor §4.3 names the exception class
   that has to be covered. A handler on `Exception` rather than `BaseException` would skip the join
   on a `CancelledError` or a `KeyboardInterrupt` during the open. No test can see that, so Mode 2
   reads the handler. **#16's verdicts, predicted from the prototypes** (3 runs each, on this host):

   | mutant | #16 |
   |---|---|
   | no join (the oracle, C) | **fails**, 3/3: the worker is alive, and its "Event loop is closed" traceback is printed |
   | `join(0)` (J0) | **fails**, 3/3 |
   | a join on the success path only | equivalent to no join on the failure path: fails |
   | a blocking `thread.join(5)` on the loop (BL) | **passes**, 3/3: survives (see O-1) |
   | a join without a close on an init failure (B) | **passes**, 3/3: survives every REQUIRED test (SD01-24) |
   | no close on an init failure (D) | **passes**. The CLI still prints one line and the process exits, but a worker thread stays alive after `main` returns |

   A join "before the error is known" has more than one form, so Mode 2 has to choose one. Two
   facts bound it. `Connection.__await__` starts the thread, so a join before `await conn` raises
   `RuntimeError("cannot join thread before it is started")`. A join with a timeout on a live
   success-path thread costs 5 s per open, and #16 does not see that.
2. **#16's isolation.** This is for Mode 2 to run. Three facts for it:
   - `testpaths = ["tests"]` collects `test_cli.py` first, so every CLI test runs before #16.
   - `asyncio.run` shuts down the default executor before it returns. By probe A, `to_thread`'s
     worker is gone when #16 looks.
   - `pyproject.toml` sets no `timeout_method`, so `pytest-timeout` uses the signal method on POSIX
     and starts no thread.

   A store that some earlier test leaves open (variant D's leftover thread is one example) would
   fail #16.
3. **M1's widening.** Answered above, and SD01-24. The brief's two sub-checks:
   - **Double close.** `aiosqlite`'s `close()` returns at once on a closed connection, so a second
     close is harmless.
   - **A join on a thread never started.** It raises `RuntimeError` and would replace the original
     error. Mode 2 reads both.
4. **Linux.** For Mode 2, and optional.
5. **#18.** M2 AC2 is §7.1 #18 verbatim. M2 line 18 defines `class CliError(Exception)`, and the
   carried must-carry asks for a REQUIRED test of the subclass. A test of
   `issubclass(CliError, Exception)` kills `CliError(BaseException)`. Predicted: killed.
6. **The version.** `pyproject.toml` holds `version = "0.1.4"`. It is byte-identical to its copy in
   the build's first commit `2618b77` and to this repository's copy (`cmp`). With the version line
   masked, it is byte-identical to §4.1's block (script). M1 line 16 and the carried must-carry
   leave it alone.

## Checks that came back clean

- **Plan provenance.**
  - `f0d2374` (14:54) carries `Source-Commit: 35d1083…` (14:50).
  - `git diff 6d90912 35d1083 -- .ai/_directives` is empty, and `35d1083` touches only the two
    `pyproject.toml` files.
  - `MILESTONE_PLAN_SD_01_Todo_CLI.md` is byte-identical to the golden.
  - The build's working tree is clean.
- **Carried text.** Each milestone's `## Carried from the directive` section is a verbatim substring
  of the golden (script).
- **§7.1 reaches its owners.** There are 34 items and 34 acceptance criteria (M1 16, M2 18), in
  order. #11's regex, #16's `0.3` s and patch target, #17's message, #25's string and every value
  of #26, #32 and #33 are in the criteria verbatim.
- **Literals reach the milestone and its prompt.**
  - Both prompts hold their contract slices, including §4.3's new sentence (M1 prompt lines
    287–290) and #16 (line 418).
  - Every backticked literal of §4.1–§4.5 that the milestone text lacks is either a `@produces`
    tag, a table-escaped `\|` signature that appears unescaped, or a restated form. The restated
    forms are `SystemExit(2)` as "exit with code `2` via argparse", `format_tasks(await store.list(...))`
    in two steps, and the `[project.scripts]` lines, which the tree holds.
  - Two items differ in substance:
    - `aiosqlite.connect`, in §4.3's "the `Connection` that `aiosqlite.connect` returns". It is
      covered by line 81's `connection._thread`, and #16 forces the split of `connect` from
      `await`.
    - `__main__.py`'s block, which is SD01-26.
- **Synthesized text never narrower than carried.**
  - M2's id-range check (lines 50–51) is the carried range.
  - M2's `main` (lines 52–63) matches the carried catches.
  - M2's `iso_datetime` bounds (line 23) are the carried bounds.
  - M1 line 81 is **wider** than its carried text, not narrower (SD01-24).
- **Synthesized additions beyond the contract.** Against todo-56-8's M1 the synthesized part
  changes wording and order, with two additions:
  - line 81's "or initializing" (SD01-24);
  - line 48's "(mode="before" or "after")" for the `ensure_utc` validator. Graded against every
    caller, this one is not a finding: a `before` validator would fail a string input, but every
    caller of `Task(...)` passes a `datetime`. The callers are `_to_task` via
    `datetime.fromisoformat`, `add` with `datetime.now` or the CLI's parsed value, and the tests.
- **No self-contradiction, and no scoped proscription broken later.** M1's "no extraneous modules"
  allows M2's `cli.py` and `__main__.py`, which are in the prescribed layout.
- **README.** It says `1` covers "an unusable database file", and C1 does not change the status.
  SD01-24's hang and SD01-25's traceback would each contradict the spirit of that line on the
  affected path, but a build has to exist before either can be shown. It is for Mode 2.
- **Hand edits.** None in this plan or in todo-56-8's, so none can recur.

## Findings: SD-01 Todo CLI

### SD01-24 (MED): the init-failure join admits a build that hangs, and no test fails during init

**Claim.**
- **The contract.** §4.3 and the carried must-carry give C1's join for a failed *open*. Neither
  says what `__aenter__` does when the open succeeds but executing the schema or the commit fails.
  The oracle closes the connection there. §4.3 says nothing on it, and no REQUIRED test covers it.
- **The plan.** M1 line 81, the planner's addition, applies the join to "opening the connection or
  initializing" and does not mention a close.
- **The tests.** No REQUIRED test fails during init. #16, #20 and gate step 4 all use
  `nope/x.db`, which fails in `sqlite3.connect` before any SQL runs.

**Mechanism.** The coder writes `__aenter__` from M1 alone and follows line 81: one `try` around
`await conn`, the schema and the commit, and an `except BaseException` that runs
`await asyncio.to_thread(conn._thread.join, 5)` and re-raises (variant B). Then:
- on `nope/x.db`, aiosqlite's `_connect` has already queued its stop item. The join returns, and
  #16 passes 3/3. #20's path gives one line in 0.00 s;
- on a file that is not a database (`todo --db notes.txt list`, or a database another program
  locked or made read-only before the table exists), `connect` succeeds and `execute(SCHEMA)`
  raises `sqlite3.DatabaseError`. Nothing has queued a stop item, so the worker is still waiting on
  its queue:
  - the join times out after 5 s;
  - `main` prints its one line and returns `1`;
  - the interpreter then waits at shutdown for the worker, a non-daemon thread, and never exits.

  By probe, `python -m todo --db notadb.db list` was killed by `timeout 15` in 3 of 3 runs, with
  one line of standard error. In-process, `main` returned `1` after 5.00 s with
  `Thread-1 (_connection_worker_thread)` still alive.

Variant D (no handler on the init path) does not hang, but it leaves the worker alive after
`main`. Both pass every REQUIRED test and every gate step. This is a build that is green, with
tests present and the prescription carried, that never exits on a common user error. It is worse
than the traceback that C1 removes. This is a departure from §6 ("each is one `todo: error: …`
line", and `1` for "an unusable database file"), not kind 3.

**Recommendation** (the cheapest durable fix is before the build).
- **Amend §4.3.** When executing the schema or committing fails, `__aenter__` closes the connection
  (`await connection.close()`) before it re-raises.
- **Pin it in #16** (keeping 34 items). Add: "and `async with TaskStore(<tmp_path>/bad.db)`, where
  `bad.db` holds bytes that are not a SQLite database, raises `sqlite3.DatabaseError`, and when it
  has raised, no thread but the main thread is alive". That property kills B and D, and C1's
  correct form passes it (variant A, by probe).
- **Optionally, a gate step 4 row:** `--db <non-database file> list` exits `1` within its timeout,
  with one line. That row sees B's hang in a real process.
- **Carry it in the golden** as a must-carry beside C1's, and re-plan.

A hand edit of M1 line 81, splitting the open path from the init path, would fix this build only.
The next plan would synthesize the line again.

### SD01-25 (MED): `aiosqlite>=0.19` admits versions without `Connection._thread`

**Claim.** §4.1 fixes the dependency as `aiosqlite>=0.19`. §4.3 prescribes
`connection._thread.join` on a failed open, and #16 patches `aiosqlite.core._connection_worker_thread`.
I read the PyPI wheels:
- in 0.19.0, 0.20.0 and 0.21.0, `class Connection(Thread)`: the connection *is* the thread, and it
  has no `_thread` and no module-level `_connection_worker_thread`;
- 0.22.0 introduces `self._thread = Thread(target=_connection_worker_thread, …)`.

So the pin admits three minor versions in which the prescribed code cannot run.

**Mechanism.** The user's environment already holds aiosqlite 0.21. For example, it shares a
virtualenv with another tool that pins `aiosqlite<0.22`. Then `pip install -e .`, as the README
says, keeps that version, because it satisfies `>=0.19`. With variant A on aiosqlite 0.21.0,
`python -m todo --db nope/x.db list` exits `1` with 39 lines of standard error:
`sqlite3.OperationalError: unable to open database file`, then "During handling…", then
`AttributeError: 'Connection' object has no attribute '_thread'`. The same happens with 0.19.0. The
oracle prints one line there (C, by probe). So on these installs, every unusable `--db` gives a
traceback, on every host and every run. That breaks §6, #20 and gate step 4 deterministically. The
known issue that C1 fixes was 17 of 200 runs, on Linux only. The build's suite cannot see this,
because the `.venv` has 0.22.1. #16 would error at its patch under an old aiosqlite, but only where
someone runs the suite, and a user does not.

The Operator accepted naming aiosqlite internals as a cost. The record's reason was that "a release
of aiosqlite that renames them fails #16 loudly". That covers a later release seen by the build's
suite. It does not cover an *earlier* release that the pin admits and that a user has installed.

**Recommendation** (the Operator decides).
- **(a)** Amend §4.1's dependency to `aiosqlite>=0.22`, and set it in this repository's and the
  build template's `pyproject.toml`. Gate step 8 compares `pyproject.toml` with the build's first
  commit, so this means re-initializing `todo-56-9`. That fits with re-planning for SD01-24.
- **(b)** Ship v0.1.4 as planned, with a release note: "requires aiosqlite 0.22 or newer; with an
  older aiosqlite, an unusable `--db` prints a traceback".
- I do not recommend a fallback in the contract (for example `getattr(connection, "_thread",
  connection)`): it names more internals to cover versions the pin could simply exclude.

### SD01-26 (LOW): `__main__.py`'s exact block reaches M2 only as a paraphrase

**Claim.** §4.5 says `src/todo/__main__.py` "is exactly" a five-line block. M2 lines 73–75 restate
it as "Import `sys` and `from .cli import main`. Invoke `sys.exit(main())` at module top-level".
That carries no fenced block and no claim of exactness, and the golden does not carry it either.
todo-56-8's M2 held the block verbatim (its line 89), so this is variation between syntheses.

**Mechanism.** A coder who adds an `if __name__ == "__main__":` guard, a docstring, or a different
import order passes #29, #34 and gate step 5. Gate step 8 byte-compares only `pyproject.toml` and
`__init__.py`. Such a build departs from a value the contract states, so it is not kind 3, but
nothing would show it. The prompt holds the block (§4.5's slice), so the coder will very likely
write it as stated.

**Recommendation.** Extend gate step 8 so that `src/todo/__main__.py` is byte-identical to §4.5's
block. This is a §7.2 edit and needs no re-plan. Otherwise Mode 2 compares the bytes.

## Observations (not findings)

- **O-1: "joined off the event loop" has no guard, and nothing outside can see it.** Variant BL
  (a blocking `conn._thread.join(5)` on the loop) passes #16 3/3, as the brief expects.
  - In this one-task CLI the loop has nothing else to run during the join, so no output, status or
    timing changes outside the process.
  - A build that blocks the loop still departs from a value §4.3 states. Mode 2 should read the
    handler and report a departure.
  - If the Operator wants a guard, this property would be one: with the queue slowed as in #16, a
    task ticking every `0.05` s alongside the failing open advances at least twice before the open
    raises.
- **O-2: the oracle's suite cannot guard C1.** It has no forced-race test and no test that fails
  during initialization. The differential will therefore show no lost guard for C1 or SD01-24. The
  promotion *gains* #16. That is the expected result, not a finding.

## Predictions for Mode 2

- **Amendable declarations:** possibly one. M1's coder may declare how it handled the init path
  (close, join, or both), since line 81 and the carried text differ there. That choice is
  SD01-24's mechanism, so follow it into the code whether or not it is declared.
- **Mutants** (part 1 is the brief's; part 2 is the values this review names). The verdicts are
  predicted from the scratch prototypes above.

| part | mutant | guard | predicted |
|---|---|---|---|
| 1 (C1) | no join on a failed open | #16 | killed (3/3 on the oracle) |
| 1 (C1) | `join(0)` | #16 | killed (3/3) |
| 1 (C1) | join on the success path only | #16 | killed |
| 1 (C1) | join before the error is known | #16 | depends on its form (watch item 1) |
| 1 (C1) | blocking join on the loop | none | **survives** (3/3), see O-1 |
| 1 (#18) | `CliError(BaseException)` | #18 | killed if the test asserts `issubclass(CliError, Exception)` |
| 2 (SD01-24) | join without a close on an init failure | none | **survives**. Probe with `--db <non-database file>`: the process hangs |
| 2 (SD01-24) | no close on an init failure | none | **survives**. A worker thread stays alive after `main` |
| 2 (SD01-25) | — | none | not a mutant: probe the build under aiosqlite 0.21.0 (wheel unpacked ahead of `site-packages` on `PYTHONPATH`) and count the lines of standard error for `--db nope/x.db list` |

## Watch items carried forward

| item | status |
|---|---|
| SD01-24 init-failure hang (new) | still-predicted. Closes when §4.3 states the init path and a REQUIRED property pins it. Until then, Mode 2 runs the probe and both part-2 mutants |
| SD01-25 the pin admits aiosqlite without `_thread` (new) | still-predicted. Closes by (a), or by the Operator accepting (b) at the close |
| SD01-26 `__main__.py` not byte-checked (new) | still-predicted. Mode 2 compares its bytes |
| AR5-1 (C1), amended at `6d90912` | cleared at the contract layer: in M1 line 81, AC16 and the carried text. Mode 2 proves it by part 1 and the optional Linux probe |
| AR5-2 (#18), amended at `6d90912` | cleared at the contract layer: in M2 AC2, line 18 and the carried text. Mode 2 proves it by `CliError(BaseException)` |

Nothing else from todo-56-8 is carried: its close packet closed every item.

**Behavior-axis verdict (predictive): findings.** 2 MED (SD01-24, SD01-25) and 1 LOW (SD01-26).
Otherwise the plan carries SD-01 as amended at `6d90912` in full.
