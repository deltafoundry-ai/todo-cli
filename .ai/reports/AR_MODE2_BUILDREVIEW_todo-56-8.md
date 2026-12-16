# Adversarial Review, Mode 2 (build review): todo-56-8

**Build:** `todo-56-8`, the fourth build of `todo` to run, and the candidate for v0.1.3.
- **Directive:** SD-01 Todo CLI as amended at `a3572ae`, `225cb3e` and `79d5b8f`.
- **Plan:** commit `6065ccd`, made from `d5f22cf`, then the hand-edit `a1cbd89`. The plan source is
  `79d5b8f`.
- **Commits:** milestones `5274596` (M1) and `7a553ea` (M2); gate commits `fed40bc` and `8b01453`.
- **Shape:** 2 milestones, a full build (not scoped).

**Read:**
- the brief `REVIEW_BRIEF_todo-56-8.md`;
- SD-01's contract and golden, and the diff of `79d5b8f`;
- `AR_MODE1_PREREVIEW_todo-56-8.md` and `PLAN_WARNINGS_todo-56-8.md`;
- the todo-56-7 build review, its pool record, close packet and declarations;
- the gate report, the gate script, its run log, `RUNS.md` and `CLEANUP.md`;
- the anchor record;
- the build's `.ai/RETROSPECTIVE.md`, `foreman_state.json`, `src/todo/`, `tests/` and git log;
- the oracle (todo-56-7: this repository's `src/` and `tests/`, equal to `v0.1.2`);
- `README.md` and `hard-assets.toml`;
- aiosqlite 0.22.1's `core.py` (for AR5-1).

**Environment:**
- Host-direct, from the build root, with the build's `.venv`: Python 3.15.2, pydantic 2.14.4,
  aiosqlite 0.22.1, pytest 9.2.0, SQLite 3.54.1, on macOS.
- Standard input was `/dev/null`, and every command had a timeout.
- The host zone is **CST (`-0600`)** with `TZ` unset.
  - Every mutant ran in the host zone. That includes those of `ensure_utc`, `iso_datetime`'s
    bounds and the default `now` (P1-01 to P1-07, P3a-04, P3a-05, P3b-04).
  - Each killing test runs under its own fixture (`Etc/GMT-2` or `UTC`).
  - The probes set `TZ` explicitly.
- **Linux, the brief's one exception:** `python:3.11-slim`, `3.12-slim`, `3.13-slim` and
  `3.15-slim` (Docker, dependencies from PyPI). Each container held a copy of the build's
  `pyproject.toml`, `README.md`, `src/` and `tests/`. The resolved versions were pydantic 2.14.4,
  aiosqlite 0.22.1 and SQLite 3.46.1. `strftime("%Y")` gives `'999'` for year 999 there, unpadded,
  as the brief says.
- The oracle's suite was copied to `ptests_parent/` for the pass, and deleted afterwards.
- The build tree is clean: `git status` is empty, there is no `todo.db`, and `src/` and `tests/`
  equal `HEAD`.

**Reviewed:** 2026-12-16.

**Pool record:** `AR_MODE2_POOL_todo-56-8.json` beside this report. It has 52 entries, and the
seed is `56008`.

## Summary

The build reproduces the contract as amended, and every amendment since todo-56-7 holds on it.
- **Code.** It is the oracle plus C1, with private names changed and the id guard moved (O1).
  - C1's bound is the literal `datetime(1000, 1, 2, tzinfo=timezone.utc)`. It is compared with the
    `ensure_utc` instant.
  - `__init__.py`, `__main__.py` and the schema are byte-identical to the contract.
  - `pyproject.toml` is byte-identical to the build's first commit, `version = "0.1.3"` included
    (C2).
- **Suites.** All 34 REQUIRED tests are present, in 56 cases, and all pass. The oracle's suite
  passes 50 of 51 against the build. The one failure is the expected C1 case
  (`test_26_due_accepts_boundaries`, `0001-01-02T00:00:00Z`).
- **The gate was honoured.** I audited it predicate by predicate. Its lifted blocks are byte-equal
  to the contract, and its leftovers are clean.
- **The mutants.** Every part-1 and part-2 mutant is killed: nine by the build's suite, and C2's
  version mutant by gate step 8.
  - **SD01-23 closes.** Both of its mutants, the inclusive `…23:59:59` and the bound at
    `…23:59:59.5Z`, are killed by #33's new `1000-01-01T23:59:59.999999Z`.
  - **AR4-1 closes.** W-10 is killed by the build's #20.
  - **O3 closes.** The upper bound one microsecond early is killed by #26.
- **The pre-review's prediction table** came out row for row. Its one predicted survivor (SD01-23)
  is killed, because #33 gained the value before the build.

What remains is two findings:
- **AR5-1 (MED): on Linux, the database error is sometimes followed by a traceback.** It is
  aiosqlite's worker thread. After a failed open, it tries to post to an event loop that
  `asyncio.run` has already closed. `todo --db nope/x.db list` printed the one `todo: error:` line,
  then a 25-line `RuntimeError: Event loop is closed` traceback:
  - on Linux, in 9 to 43 of 200 runs per image (Python 3.11 to 3.15);
  - on this host, in 0 of 200.

  v0.1.2 does the same (61 of 300). This is §6's proscription and #20's one-line property,
  broken on a platform §6 names, and nothing in the method can see it. It is also the
  "Event loop is closed" warning the brief asked about.
- **AR5-2 (LOW): the promotion loses two guards.** The oracle's unrequired `test_helpers_direct`
  and `test_package_modules` have no counterpart in the build's suite.
  - `class CliError(BaseException)` survives the build's suite and the gate (P3a-03).
  - An extra module in `src/todo/` survives the build's suite, though gate step 7 kills it (W-13).

**Promotion.** The release threshold (`hard-assets.toml` `[satellite]`) is "the gate PASS, or a FAIL
the Operator accepted; the build review read; the close packet committed". The gate passed. This
report adds nothing to that bar. AR5-1 is not a regression: v0.1.2 has it. AR5-2's lost guards are
close-packet items under precondition 7, not a promotion block.

**Behavior-axis verdict: findings.** 1 MED (AR5-1, platform-dependent, already in v0.1.2) and 1 LOW
(AR5-2). Neither is a departure of the build from the contract's text. AR5-1 is a defect that every
contract-faithful build reproduces.

## Givens

None is absent.

| given | state | how I used it |
|---|---|---|
| Gate report, script, log, `RUNS.md`, `CLEANUP.md` | present; PASS, 22 rows | audited (below) |
| Anchor record | present; CARRIED 11, SHARED 1 | I listed the verdicts per tag with `--milestones-dir … --all`, which records nothing; the committed record is unchanged. The SHARED tag is `SD-01/storage.datetime_text`. `_FORMAT` is byte-equal to §4.3, and F-01 (no fraction) is killed by both suites. `SD-01/cli.main_db_error` reads CARRIED, and AR5-1 breaks its property on Linux: presence, not truth |
| Retrospectives | M1 and M2 each say "No declarations"; two *Future Improvements* lines | followed into the code (below) |
| Plan warnings | present; one detector warning, W-1, accepted | the build names its tests by property, not by number, so W-1's numbering cannot mislabel anything |
| `interior` rows | the placeholder `id` in `add` (todo-56-4) | the build uses `Task(id=0, …)`, as the oracle does; no divergence |
| Ledger, interface catalogue, module logger | not kept / not applicable (brief) | — |

### Gate audit (§7.2 against `scripts/verify_sd_01_todo_cli.py`, sha256 `0b07be61…c1fd9518b98`)

The sha256 matches `RUNS.md`. Each predicate of §7.2 is implemented as stated:
- **Step 1.** It requires exit 0, at least one passed, and zero failed, errors, skipped, xfailed and
  xpassed, parsed from the summary line.
- **Step 2.** It checks for `todo.db` in the build root.
- **Step 3.** It runs in a new temporary directory with `TZ=UTC`. For each of the six commands it
  requires exit 0 and standard output equal byte for byte. Then it requires both files.
- **Step 4.** It runs in one new temporary directory, with one row per case:
  - equality for the three exact lines and for the out-of-range id;
  - "ends with" for `--due tomorrow`;
  - "contains" for the missing command;
  - for the database error, the amended predicate: `one_line` (ends in `\n`, exactly one `\n`),
    the prefix, and no `Traceback`. **Watch item 3 holds.**
- **Steps 5–7.** These are as §7.2 states them.
- **Step 8.** It has three rows, each comparing bytes:
  - the tree against the first commit;
  - that copy against §4.1's block, with its one `version = "…"` line masked;
  - `__init__.py` against §4.1's block.

The lifted literals are exact. I extracted §4.1's two blocks and §4.4's table from the contract and
compared them with the script's `PYPROJECT_BLOCK`, `INIT_BLOCK` and `EXAMPLE_TABLE`: all equal. The
log matches the report row for row. `CLEANUP.md` records a clean tree.

**A gate PASS on this host is one sample of a race (AR5-1).** Step 4's database row ran once, on
macOS, where the race was not seen in 200 runs. On Linux, the same row would fail in about one run
in ten.

### Declarations, retrospectives and commits

- **Declarations.** Neither milestone declares anything.
  - M1's internal choices change nothing a caller can see: the `id=0` placeholder, the `asyncio.run`
    test helper, and `add` reading back through `get`.
  - **M1's `add` inserts its raw arguments, not the validated `Task`'s fields.** The oracle inserts
    `task.title` and `task.due_at`. The validator keeps the title unstripped, and `_fmt` applies
    `ensure_utc` itself, so the stored text is the same. Kind 3.
  - M2's choices: the inline `S` cell, the `utc_zone` fixture, and the id guard inside the store
    (O1).
- **M1's *Future Improvements* line** (`pytest-asyncio`) was declined at todo-56-5, todo-56-6 and
  todo-56-7.
- **M2's *Future Improvements* line** says #24 uses fixed dates (`2000-01-01`, `2999-01-01`). They
  are correct until 2999, and §7.1 #24 does not pin them. Kind 3, no action.
- **Commits that are not `plan:` or `feat: MILESTONE_`:** the scaffold `96a07a4`, and the gate's
  `fed40bc` and `8b01453`. No pause raised a release-candidate question:
  `foreman_state.json` records only `last_processed_milestone: 2`, and no retrospective requests one.
- **The hand-edit `a1cbd89`** is backed by `79d5b8f`. It changes only M2's AC17 (amended #33),
  M2's carried section and the plan file. `git diff a1cbd89 HEAD -- .ai/milestones .ai/synthesis` is
  empty. For its being byte-equal to the planner's output, I rely on the plan-warnings record
  (a given), and did not re-run the planner.
- **No other change.** No build commit touched `pyproject.toml`, `README.md` or `.gitignore`
  (`git diff 96a07a4 HEAD` on them is empty).
- **The test files** have no duplicate definitions at module or class scope (AST scan).

### The oracle's suite against the build

50 of 51 pass. The one failure is `test_26_due_accepts_boundaries`. Its value `0001-01-02T00:00:00Z`
is refused: `todo add: error: argument --due: due time out of range: '0001-01-02T00:00:00Z'`. This is
C1, as the brief expects. The test was deselected from every oracle run. Its #33 values (`0001-…`)
are refused by both builds, and C2 touches no test.

## The brief's watch items

1. **C1's bound.**
   - `iso_datetime` parses first, then `instant = ensure_utc(value)`, then
     `instant < _MIN_DUE or not instant < _MAX_DUE`. `_MIN_DUE` is
     `datetime(1000, 1, 2, tzinfo=timezone.utc)`.
   - `ensure_utc` reads a naive value through `value.astimezone()`, as local time.
   - **The probe** ran through `.venv/bin/todo`, in `Etc/GMT-2`:
     - `1000-01-01T23:59:59.999999Z` and the naive `1000-01-02T01:00` (`23:00Z`) are refused;
     - `1000-01-02T00:00:00Z` and the naive `1000-01-02T02:00` (`00:00Z`) are accepted;
     - `9999-12-30T23:59:59.999999Z` is accepted, and `9999-12-31T00:00:00Z` is refused.
   - **The lowest accepted instant** shows with four digits in every zone I listed, on the host and on
     Linux 3.11:
     - `Etc/GMT+12`: `1000-01-01 12:00`;
     - `Asia/Manila` (pre-1845 local mean time): `1000-01-01 08:03`;
     - `America/Chicago`: `1000-01-01 18:09`;
     - `Pacific/Kiritimati`: `1000-01-01 13:30`.

     The highest shows as `9999-12-31 13:59` in `Etc/GMT-14`. Every `list` exits `0`.
   - **Mutants:** the old bound (P1-01), `<=` (P1-04), naive-as-UTC (P1-07) and both SD01-23 forms
     (P1-05, P1-06) are all killed by #26 and #33. **SD01-23 closes.**
2. **Platform independence.** I ran the build's suite in `python:3.11-slim` and `python:3.12-slim`:
   56 passed in each, with 1 warning.
   - **C1 holds on Linux.** In `python:3.11-slim`, `0999-12-31T12:00:00Z` is refused. The extremes
     store as `1000-01-02T00:00:00.000000+00:00` and `9999-12-30T23:59:59.999999+00:00`, and `list`
     shows them in five zones with exit `0`.
   - **The "Event loop is closed" warning** is `PytestUnhandledThreadExceptionWarning`, from
     aiosqlite's worker thread. It belongs to the connection to `nope/x.db` (#20): the thread is
     `Thread-7` in both runs, and #20 opens the seventh connection of the session. pytest blames
     the next test, `test_lifecycle`.
   - In-process, pytest turns the thread's exception into a warning, so the suite stays green on
     Linux too. In a real process it is a traceback on standard error. See **AR5-1**.
3. **#20's one line.** `test_unusable_database` asserts `err.endswith("\n") and err.count("\n") == 1`,
   the prefix with `path!r`, and no `Traceback`. It kills W-10 (P1-02) and a missing newline
   (P1-08). Gate step 4's row is the same predicate (above). **AR4-1 closes.**
4. **#22's table.** `test_list_table_in_utc` compares the whole output of `main(["--db", db, "list"])`,
   under a §5.3-form `UTC` fixture, with the three unindented lines plus `\n`. It kills the
   `DUE`-width mutant (P2-01) and a `DUE`-format mutant (P3a-10).
5. **The version.** `pyproject.toml` holds `version = "0.1.3"`. It is byte-identical to
   `96a07a4:pyproject.toml` and to this repository's copy. Gate step 8 kills the version mutant
   (P1-09).

## The pre-review's predictions

| prediction | outcome |
|---|---|
| Amendable declarations: none expected | none |
| old lower bound killed by the build's suite only | **killed** (P1-01); the oracle cannot see it (not run, as predicted) |
| W-10 killed only if #20 counts lines | #20 counts lines; **killed** (P1-02) |
| upper bound one µs early: killed | **killed** (P1-03) by #26 |
| SD01-23: survives unless #33 gains the µs value | #33 gained it (`79d5b8f`); **killed** both forms (P1-05, P1-06) |
| naive-as-UTC killed | **killed** (P1-07) |
| lower bound `<=` killed | **killed** (P1-04) |
| `DUE` width killed if #22 is literal | **killed** (P2-01) |
| "Event loop is closed" to examine | examined: AR5-1 |

## Watch items

| item | status |
|---|---|
| SD01-23 lower bound to the second | **closed**: the contract was edited (`79d5b8f`), and its guard kills P1-05 and P1-06 |
| AR4-1 #20 one line (`a3572ae`) | **closed**: the build's #20 and gate step 4 kill W-10 (P1-02) |
| O3 upper bound to the µs (`a3572ae`) | **closed**: #26 kills P1-03 |
| C1 (`225cb3e`) | **confirmed in build**, and closed by killed mutants (P1-01, P1-04, P1-07) and the Linux probe |
| Brief items 1–5 | **cleared by ground truth** (above), except the warning of item 2, which is AR5-1 |

None is carried into the next review. AR5-1 and AR5-2 are new findings, not watch items.

## Findings: SD-01 Todo CLI

### AR5-1 (MED): On Linux, the database error is sometimes followed by a thread traceback

**Claim.** §6 proscribes "A traceback for a runtime error of §4.4's exit table. Each is one
`todo: error: …` line (§7.1 … #20 …)". §6 now says the program targets Linux and macOS (`79d5b8f`).
On Linux, an unusable database file sometimes gives one `todo: error:` line followed by a traceback
from a background thread. The exit status stays `1`.

**Probe.** `todo --db nope/x.db list`, run repeatedly in a new directory with standard input from
`/dev/null`. A run counts when its standard error is more than one line:

| where | runs | more than one line (all with `Traceback`) |
|---|---|---|
| this host (macOS, Python 3.15.2) | 200 | 0 |
| `python:3.11-slim` | 200 | 22 |
| `python:3.12-slim` | 200 | 9 |
| `python:3.13-slim` | 200 | 20 |
| `python:3.15-slim` | 200 | 43 |
| `python:3.15-slim`, **the oracle (v0.1.2)** | 300 | 61 |
| `python:3.15-slim`, the build with the prototype fix below | 300 | 0 |

One such standard error, cut:

```text
todo: error: cannot use database 'nope/x.db': unable to open database file
Exception in thread Thread-1 (_connection_worker_thread):
Traceback (most recent call last):
  File ".../aiosqlite/core.py", line 66, in _connection_worker_thread
    future.get_loop().call_soon_threadsafe(set_result, future, result)
  ...
RuntimeError: Event loop is closed

During handling of the above exception, another exception occurred:
  ...
RuntimeError: Event loop is closed
```

**Mechanism** (read in aiosqlite 0.22.1's `core.py`):
1. `TaskStore.__aenter__` awaits `aiosqlite.connect(str(path))`. The connection's worker thread
   runs `sqlite3.connect`, which raises.
2. `Connection._connect` catches this and calls `self.stop()` without awaiting the future that
   `stop` returns. That queues `close_and_stop` for the worker, and `_connect` re-raises at once.
3. The `sqlite3.Error` reaches `main`, outside `asyncio.run`, which closes the event loop.
4. The worker thread, which is not a daemon, then runs `close_and_stop`. It calls
   `call_soon_threadsafe(set_result, …)` on the closed loop. That raises, and so does its
   `set_exception` fallback.
5. `threading.excepthook` prints both to standard error while the interpreter waits for the thread.
   Whether step 4 comes after step 3 is a race. macOS's scheduling hides it, and Linux's shows it.

**Why nothing caught it:**
- Every check in the method runs on macOS.
- In-process, pytest catches the thread's exception as a warning, so the build's #20 passes even on
  Linux. capsys never sees the traceback.
- Gate step 4 runs the command once, on the host.
- The anchor detector scores `SD-01/cli.main_db_error` CARRIED.

**Grade:** kind 2. §6 states the property, and a script reading `todo`'s standard error sees the
difference. It is not the build's departure:
- `TaskStore.__aenter__` does what §4.3 prescribes;
- v0.1.2 behaves the same.

The contract is silent on the library's teardown. So every contract-faithful build reproduces this,
and every release so far has carried it.

**Ring:** isolation, on Linux. A run of M1's storage and M2's `main` together shows it. On this
host, no ring shows it.

**Recommendation** (the Project Architect's to decide; options, not edits):
- **Fix it in the prescription.** §4.3 could require that `__aenter__`, when opening the connection
  fails, waits for aiosqlite's worker thread to finish before re-raising. The prototype I probed
  (scratch copy only; 0 of 300 on Linux):

  ```python
  conn = aiosqlite.connect(str(self._path))
  try:
      await conn
  except BaseException:
      await asyncio.to_thread(conn._thread.join, 5)
      raise
  ```

  It reads aiosqlite's private `_thread`. If the Architect prefers a public route, the
  alternatives are a pinned aiosqlite version with this note, or a report upstream (aiosqlite's
  `_connect` does not await the future `stop()` returns). I did not prototype either.
- **Give it a guard the host can run.** A REQUIRED test can force the race: wrap
  `aiosqlite.core._connection_worker_thread` so that the worker waits briefly before it handles
  its stop item. Then make the test fail on `PytestUnhandledThreadExceptionWarning` (a
  `filterwarnings("error::…")` mark). That turns a Linux-only race into a deterministic failure
  on any platform. It binds a test to library internals, which is the cost.
- **Or reconsider the Linux gate step** the Operator declined. Two defects in two builds, C1's
  `%Y` and this one, were Linux-only and invisible to every host-direct check. A step that runs the
  database row many times in `python:3.11-slim` would have caught this one.

### AR5-2 (LOW): Promotion loses two guards: `CliError`'s base class and the module list

**Claim.** todo-56-7's suite, the oracle, has two unrequired tests that this build's suite does not
replace. The pool (a) sample found both as differentials:
- **P3a-03:** `class CliError(BaseException)`. §4.4 states `class CliError(Exception)`.
  - The build's suite passes, 56 of 56, and so does the gate.
  - The oracle's `test_helpers_direct` fails: `assert isinstance(CliError("x"), Exception)`.
  - The CLI's behaviour is unchanged (`todo done 7`: one line, exit `1`).
  - A caller of `run` that catches `Exception` misses the error: probed, it escapes as a traceback.
  - Re-run by hand.
- **W-13:** an extra module, `src/todo/util.py`.
  - The build's suite passes.
  - The oracle's `test_package_modules` fails.
  - Gate step 7 fails. §6 assigns this property to step 7, so every future build still has that
    guard.
  - Re-run by hand.

**Grade:**
- **P3a-03** departs from a value the contract states, so it is not kind 3, though the only reader
  is a caller of `run` outside `main`, and none exists today. No other guard holds it after the
  promotion.
- **W-13's** loss is the promoted suite's only. The gate still holds it.

**Ring:** isolation. §7.1 pins neither property, so a run of M2 alone shows the gap.

**Recommendation.**
- For `CliError`: add "`CliError` is a subclass of `Exception`" to an existing §7.1 item (for
  example #18). Or decline it as having no caller outside `main`. The other half of
  `test_helpers_direct`, `iso_datetime` raising `ArgumentTypeError` for unparseable text, is
  guarded by the build's #17 (F-02, killed).
- For the module list: no amendment is needed, because gate step 7 holds it. Record the loss under
  precondition 7 and decline it.

## Observations (not findings)

- **O1. The id guard's order changed back (kind 3, declined at the todo-56-6 and todo-56-7
  closes).**
  - The build checks the id range inside `async with TaskStore(args.db)`. v0.1.2 checks it before
    opening the store.
  - Probed, two differences are visible:
    - `todo done 99999999999999999999` in an empty directory leaves a `todo.db` in the build, and
      none in v0.1.2;
    - `todo --db nope/x.db done 99999999999999999999` reports the database error in the build, and
      `no task with id …` in v0.1.2. Both exit `1`.
  - §4.4 says only "without passing it to the store", and the build does not pass it. The oracle
    has no test for the order, so there is no differential. The promotion changes this behaviour
    from v0.1.2.
- **O2. `run`'s unreachable last line.** It raises `CliError(f"unknown command …")`, as todo-56-7's
  did (O4 there). It is unreachable through `main`, and the contract is silent on it. Kind 3.
- **O3. The promoted suite gains guards (kind 4, by amendment).** The build's #20 kills W-10, and
  its #26 and #33 hold both bounds to the microsecond. The oracle's suite kills neither W-10 nor any
  C1 mutant, so the promotion restores AR4-1's guard and adds C1's.
- **O4. P3b-09's oracle verdict is "survives" for a known reason.** The oracle's only date-alone
  case (`2030-01-01`) is in the deselected `test_26_due_accepts_boundaries`. The build's #26 kills
  the mutant. It is not a differential.
- **README.** I read it against the build, and none of its claims is contradicted:
  - the walkthrough is gate step 3, byte for byte;
  - the exit statuses, including "`2` … a due time … out of range";
  - the ordering, "most overdue first" (`ORDER BY due_at, id`);
  - the accepted forms of `--due`, including `2030-01-31T15:00:00Z`.

  The README states no range and never promises one line of standard error, so AR5-1 contradicts
  §6, not the README.

## Mutation results

Each suite was run with `-x` and its files in ascending runtime (models, storage, CLI), serially,
from the build root:
- the build's suite on every mutant;
- the oracle's suite, with `test_26_due_accepts_boundaries` deselected, on every part-3 mutant, on
  every follow-up and on every build survivor;
- the gate script on every build survivor.

No kill rested on a timeout, and no mutant left a `todo.db` in the build root.

**Part 1** (the amendments `a3572ae`, `225cb3e`, `79d5b8f` and `d5f22cf`):

| id | property (guard) | build suite | oracle / gate |
|---|---|---|---|
| P1-01 | C1 lower bound back to `0001-01-02` | killed, #33 `1000-01-01T23:59:59Z` | — |
| P1-02 | W-10: a second line after the database error (AR4-1) | killed, #20 | — |
| P1-03 | upper bound one µs early (O3) | killed, #26 `9999-12-30T23:59:59.999999Z` | — |
| P1-04 | lower bound `<=` | killed, #26 `1000-01-02T00:00:00Z` | — |
| P1-05 | SD01-23: refuses up to and including `1000-01-01T23:59:59` | killed, #33 `1000-01-01T23:59:59.999999Z` | — |
| P1-06 | SD01-23: bound at `1000-01-01T23:59:59.5Z` | killed, #33 `…23:59:59.999999Z` (re-run by hand) | — |
| P1-07 | naive value compared as UTC | killed, #33 `1000-01-02T01:00` | — |
| P1-08 | database error without its newline | killed, #20 | — |
| P1-09 | `version = "0.1.2"` (C2) | survives | oracle survives; **gate step 8 FAIL** (first row) |

**Part 2** (the pre-review's predictions not already in part 1): P2-01, `due_width = 3`, killed by
#22.

**Part 3 (a), drawn** (seed `56008`, 10 of the 30 oracle tests whose names the build does not
define):

| id | pool test (todo-56-7) | property | build | oracle |
|---|---|---|---|---|
| P3a-01 | `test_list_and_overdue_ordering` | same-instant overdue tasks in id order | killed, #12 | killed |
| P3a-02 | `test_task_normalizes_datetimes` | validator on `due_at` too | killed, #1 | killed |
| P3a-03 | `test_helpers_direct` | `CliError(Exception)` | **survives**; gate PASS | killed: **differential** (AR5-2) |
| P3a-04 | `test_is_overdue_without_now` | default `now` is the UTC instant | killed, #2 | killed |
| P3a-05 | `test_ensure_utc_aware_and_naive` | a naive value is local time | killed, #1 | killed |
| P3a-06 | `test_is_overdue_with_now` | strict `<` | killed, #2 | killed |
| P3a-07 | `test_add_blank_titles_write_nothing` | validate before SQL | killed, #5 | killed |
| P3a-08 | `test_24_status_markers_and_overdue_filter` | `--overdue` filters | killed, #24 | killed |
| P3a-09 | `test_19_empty_title` | whitespace-only title rejected | killed, #3 | killed |
| P3a-10 | `test_22_example_table_in_utc` | `DUE` format `%H:%M` | killed, #22 | killed |

**Part 3 (a), widened in full** (trigger: P3a-03, whose property §4.4 states by value):

| id | pool test | property | build | oracle |
|---|---|---|---|---|
| W-01 | `test_17_invalid_due_text` | the ISO message's example | killed, #17 | killed |
| W-02 | `test_18_unknown_id` | `done`'s no-task message | killed, #18 | killed |
| W-03 | `test_20_unusable_database` | the path as `repr` | killed, #20 | killed |
| W-04 | `test_21_lifecycle` | done marker `x` | killed, #21 | killed |
| W-05 | `test_25_format_tasks_alignment` | `ID` right-aligned | killed, #21 | killed |
| W-06 | `test_27_missing_command` | a command is required | killed, #27 | killed |
| W-07 | `test_28_default_db_in_cwd` | `DEFAULT_DB` | killed, #28 | killed |
| W-08 | `test_29_subprocess_add` | `__main__` passes argv | killed, #29 | killed |
| W-09 | `test_30_other_exceptions_propagate` | `main` catches `OSError` around `run` | killed, #30 | killed |
| W-10 | `test_30_enospc_from_print_propagates` | `print` catches `OSError` | killed, #30 | killed |
| W-11 | `test_33_due_out_of_range` | the `OverflowError` arm | killed, #33 | killed |
| W-12 | `test_34_broken_pipe_exits_one_silently` | no `dup2` | killed, #34 | killed |
| W-13 | `test_package_modules` | an extra module | **survives**; **gate step 7 FAIL** | killed: **differential** (AR5-2) |
| W-14 | `test_db_raises_when_not_open` | `.db` kept after an exception exit | killed, #16 | killed |
| W-15 | `test_23_due_shown_in_local_zone` | covered by P3b-05 | killed | killed |
| W-16 | `test_31_help_output` | covered by P3b-03 | killed | killed |
| W-17 | `test_32_out_of_range_ids` | covered by P3b-01 | killed | killed |
| W-18 | `test_due_time_zone_roundtrip` | covered by P3a-05 | killed | killed |
| W-19 | `test_stored_format` | covered by F-01 | killed | killed |
| W-20 | `test_26_due_accepts_boundaries` | skipped: fails on the unmutated build (C1), so it gives no verdict | — | — |

**Part 3 (b)** (10 of todo-56-7's 34 `next_review_pool_b`, seed `56008`):

| id | pool test | property | build | oracle |
|---|---|---|---|---|
| P3b-01 | `test_id_out_of_range` | id range guard | killed, #32 | killed |
| P3b-02 | `test_blank_title` | the blank-title message | killed, #19 | killed |
| P3b-03 | `test_help_output` | `--db` metavar | killed, #31 | killed |
| P3b-04 | `test_iso_datetime_returns_parsed` | returns the parsed value | killed, #23 | killed |
| P3b-05 | `test_due_shown_in_local_time` | `DUE` in local time | killed, #23 | killed |
| P3b-06 | `test_single_writer_style_cli_uses_run_result` | the newline after the output | killed, #19 | killed |
| P3b-07 | `test_list_overdue` | overdue ordered by `due_at` | killed, #12 | killed |
| P3b-08 | `test_help_texts` | `done`'s help | killed, #31 | killed |
| P3b-09 | `test_due_accepted` | a date alone | killed, #26 | survives (O4) |
| P3b-10 | `test_unusable_database` | covered by P1-02 | killed | — |

**Follow-ups:**
- F-01: stored text without its fraction (the SHARED tag). Killed by both suites.
- F-02: `iso_datetime` raises `ValueError` for unparseable text. Killed by the build's #17 and the
  oracle's #17.

**Re-verified by hand, outside the driver:** P3a-03 and W-13 (the two differentials) and P1-06 (a
clean result).

**Pool names.** In the pool record, `ptests_parent/` names this review's oracle (todo-56-7, v0.1.2).
The pool (b) entries carried from earlier records keep those records' prefixes. The property is
what each entry records.

## Yield and cost

**The mutation set by part.** All runs were serial and host-direct, from the build root. The mean
suite run was 0.8 s, for the build's suite and the oracle's alike.

| part | mutants (+ covered/skipped) | suite runs | suite time | findings |
|---|---|---|---|---|
| 1 | 9 | 11 (9 build, 1 oracle, 1 gate) | 12 s | none (three closures: SD01-23, AR4-1, O3; C1 confirmed) |
| 2 | 1 | 1 | 1 s | none |
| 3 (a) drawn | 10 | 21 (10 build, 10 oracle, 1 gate) | 16 s | **AR5-2** (P3a-03) |
| 3 (b) drawn | 9 (+1) | 18 (9 build, 9 oracle) | 15 s | none |
| 3 (a) widened | 14 (+5, +1 skipped) | 29 (14 build, 14 oracle, 1 gate) | 26 s | **AR5-2** (W-13) |
| follow-ups | 2 | 4 | 3 s | none |
| **total** | **45 (+7)** | **84** | **≈ 75 s** | 1 MED, 1 LOW |

**The Linux probes**, which are outside the mutation set:
- 2 suite runs (3.11, 3.12);
- 1,100 runs of the database command (200 per image, 300 for the oracle, 300 for the prototype
  fix);
- one C1 walk on 3.11.

They took about 6 minutes of wall-clock time, mostly container setup and installation from PyPI.

**Each finding's evidence:**
- **AR5-1:** `probe` (`todo --db nope/x.db list` repeated in four Linux images). It was pointed to by
  a `given`: the architect's note of the warning, and the brief's watch item 2. A `read` of
  aiosqlite's `_connect` explains it.
- **AR5-2:** `differential` (P3a-03 drawn, W-13 from the widening). Both were re-run by hand.

**Each widening:**
- **Trigger:** P3a-03, a differential whose property has a reader. The contract states
  `class CliError(Exception)` by value.
- **Step:** full, since the projected cost was under a minute. The 20 undrawn entries gave
  14 mutants, 5 covered and 1 skipped. Nothing in pool (a) is `not sampled`.
- **Findings only the widening produced:** W-13, AR5-2's second half.
- **Pool (b)** had no survivor, so it was not widened. Its 24 undrawn entries are recorded as
  `not sampled`.

**Slices and method:**
- **No slices:** one directive, one in-place pass. Each suite run had a fresh
  `PYTHONPYCACHEPREFIX`, with `PYTHONDONTWRITEBYTECODE=1`. The original bytes were restored and
  sha-checked after each mutant.
- **Sanity:** the driver records kills and survivals alike. P1-09 survives both suites and fails
  the gate, and three verdicts were re-run by hand.
- **Skipped:**
  - the oracle's suite on part-1 and part-2 mutants that the build's suite kills (recorded
    `not run`);
  - `test_26_due_accepts_boundaries` from every oracle run (the C1 failure).
- **Added:**
  - the gate script on every build survivor;
  - `iso_datetime`'s boundary values through the CLI;
  - the accepted extremes listed in seven zones on the host and five on Linux;
  - the id-guard order against v0.1.2 (O1);
  - the Linux suite runs and the repeated database probe with its prototype fix (AR5-1);
  - the AST scan.
- **Working directory:** every verdict holds for the build root, the tree's canonical directory.
