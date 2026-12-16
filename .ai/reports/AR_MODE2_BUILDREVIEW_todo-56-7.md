# Adversarial Review, Mode 2 (build review): todo-56-7

**Build:** `todo-56-7`, the third build of `todo` to run, and the candidate for v0.1.2.
- **Directive:** SD-01 Todo CLI as amended at `7433311` and `239d476`.
- **Plan:** commit `84d3983`, made from `fc0536c`, then the hand-edit `e208603`. The plan source is
  `239d476`.
- **Commits:** milestones `939be69` (M1) and `4d8e8c2` (M2); gate commits `1fea6d6` and `e1e136d`.
- **Shape:** 2 milestones, a full build (not scoped).

**Read:**
- the brief `REVIEW_BRIEF_todo-56-7.md`;
- SD-01's contract, golden and `.architect.md`;
- `AR_MODE1_PREREVIEW_todo-56-7.md` and `PLAN_WARNINGS_todo-56-7.md`;
- the todo-56-6 build review, its pool record, close packet and declarations;
- the gate report, the gate script, its run log, `RUNS.md` and `CLEANUP.md`;
- the anchor record;
- the build's `.ai/RETROSPECTIVE.md`, milestones, `foreman_state.json`, `src/todo/`, `tests/` and
  git log, including the hand-edit `e208603`;
- the oracle (todo-56-6: this repository's `src/` and `tests/`, v0.1.1);
- `README.md` and `hard-assets.toml`.

**Environment:**
- Host-direct, from the build root, with the build's `.venv`: Python 3.15.2, pydantic 2.14.4,
  aiosqlite 0.22.1, pytest 9.2.0, SQLite 3.54.1.
- Standard input was `/dev/null`, and every command had a timeout.
- The host zone is **CST (`-0600`)** with `TZ` unset.
  - Every test that depends on the zone fixes it itself (`Etc/GMT-2` or `UTC`).
  - The `ensure_utc`, `iso_datetime` and default-`now` mutants (P1-06, P1-15, P1-18, P2-01) ran
    in the host zone. Each one's killing test runs under its own fixture.
  - The probes set `TZ` explicitly.
- The oracle's suite was copied to `ptests_parent/` for the pass, and deleted afterwards.
- The build tree is clean: `git status` is empty, there is no `todo.db`, and `src/` is
  byte-identical to `4d8e8c2`.

**Reviewed:** 2026-12-16.

**Pool record:** `AR_MODE2_POOL_todo-56-7.json` beside this report. It has 60 entries; the seeds
are `56007` (the draws) and `56008` (the first widening).

## Summary

The build reproduces the contract, and every amendment since todo-56-6 holds on it.
- **Code.** It is the oracle plus B1, with private names changed and one unreachable line changed.
  - B1's margin compares the `ensure_utc` instant with the two literal bounds.
  - `__init__.py`, `__main__.py` and the schema are byte-identical to the contract.
  - `pyproject.toml` is byte-identical to the build's first commit, `version = "0.1.2"` included
    (B2).
- **Suites.** All 34 REQUIRED tests are present, in 51 cases, and all pass. The oracle's suite
  passes 53 of 53 against the build, so no failure needed triage against B1 or B2.
- **The gate was honoured.** I audited it predicate by predicate. Its lifted blocks are
  byte-equal to the contract, and its leftovers are clean.
- **The mutants.** Every part-1 mutant is killed: 18 by the suite, and the two `pyproject.toml`
  mutants by gate step 8.
  - SD01-21 and SD01-22 close by killed mutants: the naive-as-UTC mutant by #33's naive case, and
    the `DUE`-width mutant by #22's literal.
  - AR3-1 to AR3-5 hold on this build.
- **The prediction table.** The pre-review's table came out row for row. Its one predicted
  survivor (P2-01, the upper bound to the microsecond) survives, and the build holds the literal
  bound.

What remains is two LOW findings:
- **AR4-1: a guard the promotion would lose.** §6 says the database error is one `todo: error:`
  line, and cites #20 for it. §7.1 #20 does not ask for one line, so the build's #20 does not pin
  it, and neither does gate step 4. The oracle's `test_unusable_database` kills a mutant that
  prints a second line, and the build's suite and the gate miss it. Found only by the full
  widening of pool (a).
- **AR4-2: a README claim the build contradicts.** The README gives `1` when "standard output is
  closed before `todo` has printed". `todo --help` into a closed pipe exits `120`, with a
  `BrokenPipeError` note on standard error. The build follows §4.4, which scopes the quiet `1` to
  "while `main` prints"; v0.1.1 behaves the same.

**Promotion.** The release threshold (`hard-assets.toml` `[satellite]`) is "the gate PASS, or a FAIL
the Operator accepted; the build review read; the close packet committed". The gate passed. This
report adds nothing to that bar. AR4-1's lost guard is a close-packet item under precondition 7,
not a promotion block.

**Behavior-axis verdict: findings.** There are 2 LOW findings against SD-01 and its README. Neither
blocks, and neither is a defect in how the build reproduces the contract.

## Givens

None is absent.

| given | state | how I used it |
|---|---|---|
| Gate report, script, log, `RUNS.md`, `CLEANUP.md` | present; PASS, 22 rows | audited (below) |
| Anchor record | present; CARRIED 11, SHARED 1 | I listed the verdicts per tag with `--milestones-dir … --all`, which records nothing; the committed record is unchanged. The SHARED tag is `SD-01/storage.datetime_text`. I checked it by hand: `_FORMAT` is byte-equal to §4.3, and F-01 (no fraction) is killed by both suites |
| Retrospectives | M1 and M2 each say "No declarations"; three *Future Improvements* lines | followed into the code (below) |
| Plan warnings | present; one detector warning, W-1, accepted | answered under watch item 5 |
| `interior` rows | the placeholder `id` in `add` (todo-56-4) | the build uses `id=0`, as the oracle does; no divergence |
| Ledger, interface catalogue, module logger | not kept / not applicable (brief) | — |

### Gate audit (§7.2 against `scripts/verify_sd_01_todo_cli.py`, sha256 `d0089ec6…9c0e5fa1`)

Each predicate of §7.2 is implemented as stated:
- **Step 1.** It requires exit 0, at least one passed, and zero failed, errors, skipped, xfailed and
  xpassed, parsed from the summary line. `testpaths` keeps any `ptests_parent/` out of it.
- **Step 2.** It checks for `todo.db` in the build root.
- **Step 3.** It runs in a new temporary directory with `TZ=UTC`. For each of the six commands it
  requires exit 0 and standard output equal byte for byte. Then it requires both files.
- **Step 4.** It runs in one new temporary directory, as §7.2 says, with one row per case:
  - equality for the three exact lines and for the out-of-range id;
  - "ends with" for `--due tomorrow`;
  - "contains" for the missing command;
  - "starts with" plus no `Traceback` for the database error. That is §7.2's predicate, and AR4-1
    is about what it leaves out.
- **Steps 5–7.** These are as §7.2 states them.
- **Step 8.** It has three rows, each comparing bytes (AR3-5 holds):
  - the tree against the first commit;
  - that copy against §4.1's block, with its one `version = "…"` line masked;
  - `__init__.py` against §4.1's block.

The lifted literals are exact. I extracted §4.1's two blocks and §4.4's table from the contract
and compared them with the script's `PYPROJECT_BLOCK`, `INIT_BLOCK` and `TABLE`: all equal.

The report's demonstrations hold. I reproduced the CRLF one as P1-20: step 8's first row fails,
and every other row passes. A version change (P1-19) fails the same row.

The log matches the report row for row. `CLEANUP.md` records a clean tree. No gate step covers B1;
#26 and #33 do, and all of B1's mutants are killed by them.

### Declarations, retrospectives and commits

- **Declarations.** Neither milestone declares anything.
  - M1's internal choices change nothing a caller can see: the `id=0` placeholder, the `asyncio.run`
    test helper, and re-reading through `_fetch`.
  - M2's are the same: `_status`, `_no_task`, and the guard before the store opens. The guard
    order is the subject of observation O1.
- **M1's *Future Improvements* line** (`pytest-asyncio`) was declined at todo-56-5 and todo-56-6.
- **M2's two *Future Improvements* lines:**
  - "Phase 1 noted that Contract §4.4 was not available to it." A coding agent sees the milestone,
    not the contract. M2 and its carried text restate every §4.4 literal the code needs. I
    compared the code's literals with the contract, and all match. Nothing to amend.
  - "The unreachable `raise CliError("unknown command …")` … could be removed." See observation
    O4.
- **Commits that are not `plan:` or `feat: MILESTONE_`:** the scaffold `678c2b1`, and the gate's
  `1fea6d6` and `e1e136d`. No pause raised a release-candidate question:
  `foreman_state.json` records only `last_processed_milestone: 2`, and no retrospective requests one.
- **The hand-edit `e208603`** is backed by `239d476`.
  - M2's AC17 is §7.1 #33 as amended.
  - The `iso_datetime` line restates §4.4's "as `ensure_utc` gives it".
  - The carried section and plan file are the planner's output from the amended golden. Its
    commit says so, and M2 line 218 quotes the table.
  - A re-plan from `239d476` reproduces each hunk from the directive, so it does not recur.
- **No other change.** `git diff e208603 HEAD -- .ai/milestones .ai/synthesis` is empty, and no
  build commit touched `pyproject.toml`, `README.md` or `.gitignore`.
- **The test files** have no duplicate definitions at module or class scope (AST scan).

### The oracle's suite against the build

53 of 53 pass. There was nothing to triage against B1: the oracle's only due times near the ends,
`0001-01-01T00:30` and `9999-12-31T23:30:00-01:00`, are refused by both builds. B2 touches no test.

## The brief's watch items

1. **B1's four boundary instants.**
   - `iso_datetime` converts first and compares after: `instant = ensure_utc(value)` (a naive value
     read as local time), then `instant < _MIN_DUE or instant >= _MAX_DUE`.
   - The bounds are the literals `datetime(1, 1, 2, tzinfo=timezone.utc)` and
     `datetime(9999, 12, 31, tzinfo=timezone.utc)`.
   - **The probe.** I ran 19 inputs in six zones (`Etc/GMT-2`, `UTC`, `Etc/GMT+2`, `Etc/GMT-14`,
     `Etc/GMT+12`, `America/Chicago`) through the build's `iso_datetime`. Every verdict equals the
     pre-review's prototype of §4.4. In the fixed zone:
     - the naive `0001-01-02T00:00` and `…T01:00` are refused by the margin, and `…T03:00` is
       accepted (UTC `01:00Z`);
     - every naive value on `9999-12-31` is refused by conversion;
     - the naive `9999-12-30T23:00` is accepted (UTC `21:00Z`). It is refused in `Etc/GMT+2`,
       `Etc/GMT+12` and `America/Chicago`.
   - The four `Z` instants of #26 and #33 fall on the right side.
   - `9999-12-30T23:59:59.999999Z` is accepted, as §4.4 says (observation O3).
   - **Mutants:** P1-01 to P1-06 are all killed, and the naive-as-UTC mutant (P1-06) is killed by
     #33's `0001-01-02T01:00`. **SD01-21 closes.**
2. **The order of B1's checks.**
   - Both conversion arms exist, as `except (ValueError, OverflowError)`.
   - `9999-12-31T23:30:00-01:00` is refused with `due time out of range: …` in all six zones, and
     no input gives a traceback.
   - The ISO-8601 check comes first: `nonsense` and `2030-13-01` give the ISO message in every
     zone.
   - **Mutants:** dropping either arm is killed (P1-07 and P1-08). So is mapping a conversion
     failure to the ISO message (P1-09) and a parse failure to the range message (P1-10, by #17).
3. **Rows already stored.** The build still breaks on them.
   - **The probe.** I made databases with v0.1.x-format rows. `9999-12-31T23:00:00.000000+00:00`
     makes `todo list` end in `OverflowError: date value out of range` under `Etc/GMT-2` and
     `Etc/GMT-14`. `0001-01-01T05:00:00.000000+00:00` does the same under `Etc/GMT+12` (exit 1,
     a traceback).
   - **`done` does not recover.** `format_tasks` renders the `DUE` cell of a done task too, so
     `list` still fails after `done`.
   - **`rm` does recover, but only by id.** The id has to be known, or read from `list` under
     another `TZ`.
   - **Grade:** kind 2, a traceback from `list`. It is the same for every contract-faithful build,
     since §4.4 prescribes `due_at.astimezone()` with no fallback.
   - **Not the directive's accidental gap:** `.architect.md` records the Operator's decision at
     `7433311` that rows already stored are not migrated, and that the fallback cell was declined.
   - **Out of scope.** See O2 for a release-note line.
4. **#22 through `main`.** `test_22_example_table_in_utc` (`tests/test_cli.py:93`) works as follows:
   - it runs under a fixture of §5.3's form with `UTC`;
   - it calls `main` for both `add`s and for `list`;
   - it compares the whole printed output with the three literal lines plus `\n`. It does not
     compare with a string `format_tasks` renders.

   **Mutants:** the `DUE`-width mutant (P1-13) and the title-sort mutant (P1-12) are killed by it.
   **SD01-22 closes**, and so does AR3-2. The oracle's own suite does not kill P1-12 (observation
   O5), so with this build the promoted suite gains that guard.
5. **W-1's numbering.** The build names its CLI tests by §7.1's numbers (`test_17_…` to
   `test_34_…`), not by M2's local ones, so nothing is mislabelled. Counted by property, all 34 are
   present:
   - **#1–#4:** `test_ensure_utc_aware_and_naive`, `test_task_normalizes_datetimes`,
     `test_is_overdue_without_now`, `test_is_overdue_with_now`, `test_blank_title_rejected[×3]`,
     `test_title_kept_unstripped`, `test_created_at_required`;
   - **#5–#16:** the twelve storage tests, one per item;
   - **#17–#34:** `test_17_…` to `test_34_…`. #30 has four cases, #32 four and #33 five.

   Each asserts its §7.1 property as stated, including every zone fixture §7.1 asks for (#1, #2,
   #9, #13, #22–#24, #26, #33). Two tests are not required: `test_helpers_direct` and
   `test_package_modules`. The second globs only `*.py`, so it avoids the defect for which
   todo-56-6's `test_package_layout` was declined. The local numbering cost nothing.
6. **The version.**
   - `pyproject.toml` holds `version = "0.1.2"`.
   - It is byte-identical to `678c2b1:pyproject.toml` and to this repository's copy.
   - With its version line masked, it equals §4.1's block.
   - Gate step 8 kills both a version change (P1-19) and a CRLF rewrite (P1-20).

## The pre-review's predictions

| prediction | outcome |
|---|---|
| Amendable declarations: none expected | none |
| naive-as-UTC margin survives unless #33 gains a naive case | #33 gained it (`239d476`); **killed** (P1-06) |
| `DUE` width killed only by a literal #22 | #22 is literal; **killed** (P1-13) |
| upper bound `datetime.max - 1 day` survives | **survives** (P2-01); the build holds the literal bound (O3) |
| one `try`, one message: killed | **killed** both ways (P1-09, P1-10) |
| only `ValueError` caught: killed | **killed** (P1-07) |
| lower bound `<=`: killed | **killed** (P1-03) |

## Watch items

| item | status |
|---|---|
| SD01-21 naive values at B1's margin | **closed**: the contract was edited (`239d476`), and its guard (#33's naive case) kills P1-06 |
| SD01-22 §4.4's table absent from M2 | **closed**: the golden quotes it (`239d476`), M2 carries it, and #22 compares with the literal and kills P1-13 |
| Brief items 1, 2, 4, 5, 6 | **cleared by ground truth** (above) |
| Brief item 3, rows already stored | **cleared** as an Operator-decided scope (O2) |

None is carried into the next review.

## Findings: SD-01 Todo CLI

Both are LOW, and each is a candidate amendment for the Project Architect.

### AR4-1 (LOW): The database error's "one line" is guarded only by the oracle; promotion loses it

**Claim.** §6 proscribes "A traceback for a runtime error of §4.4's exit table. Each is one
`todo: error: …` line (§7.1 #18, #19, #20, #32, #33)." Of the tests it cites, #18, #19 and #32 pin
standard error exactly, so they pin one line. #20 pins only a prefix and the absence of
`Traceback`. Gate step 4's database row is the same predicate. The build's #20 is faithful to §7.1
#20, so after promotion nothing guards that the database error is one line. The oracle's
`test_unusable_database` holds it today, with `assert err.count("\n") == 1`.

**Mechanism.** W-10 adds a second `print` to `main`'s `sqlite3.Error` branch (a hint line, a
plausible "helpful" drift). Then `todo --db nope/x.db list` prints:

```text
todo: error: cannot use database 'nope/x.db': unable to open database file
hint: check that the directory exists
```

and exits `1`. The results:
- the build's suite passes, 51 of 51;
- the gate passes, every row;
- the oracle's `test_unusable_database` fails (`2 == 1`).

I re-ran it by hand: the same verdicts. Once `tests/` is replaced by this build's, a regression of
this kind reaches a release unseen. It is kind 2: §6 states the property, and a script reading
`todo`'s standard error sees the difference.

**Ring:** isolation. #20 is narrower than §6's citation in the contract itself, so a run of M2 shows
it.

**Recommendation.**
- **Amend §7.1 #20:** "standard error is one line, which starts with
  `f"todo: error: cannot use database {path!r}: "`, and holds no `Traceback`". Make gate step 4's
  `--db nope/x.db list` row the same predicate.
- **§6's citation of #33** has a wording slip. #33's refusal is argparse's, and it prints two lines
  (`usage: …`, then `todo add: error: argument --due: due time out of range: …`), not a
  `todo: error:` line. The amendment could cite #33 only for "no traceback". This part is kind 3.
- **For this promotion:** the todo-56-6 close packet declined re-applying an oracle test beside the
  promoted suite, because `tests/` is build-owned. If the Operator keeps that route closed, the
  property is unguarded from v0.1.2 until the next build. It is a close-packet item, not a
  promotion block.

### AR4-2 (LOW): The README's closed-output exit status is contradicted by `--help`

**Claim.** The README's *Exit status* says `1` "when standard output is closed before `todo` has
printed".
- With the read end of standard output closed, `todo list` and `todo add z` exit `1` silently, as
  claimed.
- `todo --help` and `todo add --help` exit `120`, and standard error reads
  `Exception ignored while flushing sys.stdout:` followed by
  `BrokenPipeError: [Errno 32] Broken pipe` (probe).

**Mechanism.** argparse prints help inside `parse_arguments`, before `main`'s `print`, and exits
through `SystemExit(0)`. Python's shutdown flush then fails. §4.4 scopes the quiet `1` to standard
output "closed by its reader while `main` prints", an amendment the todo-56-6 close made for this
very case. So the build is right, and v0.1.1 behaves the same. The README, rewritten at `0ec5150`,
kept the broader wording.

**Grade:** documentation the build contradicts, which the brief asks to report. A shell user who
pipes `todo --help` into a closed reader sees `120`, not the documented `1`.

**Ring:** isolation. Any run of the built CLI shows it.

**Recommendation.** Narrow the README to the contract, for example "… and when standard output is
closed while `todo` prints a command's result". The README is updated at promotion, before the
release, so this needs no directive change.

## Observations (not findings)

- **O1. The id guard's order against the store's opening (P3a-04, a differential, kind 3).**
  Moving `run`'s out-of-range guard inside `async with TaskStore(...)` passes the build's suite and
  the gate. The oracle's `test_id_guard_skips_store` kills it. The only visible differences:
  - the store file is created before the refusal;
  - with an unusable path and an out-of-range id, the database error wins.

  §4.4 says only "without passing it to the store", and the mutant still does not pass it. The
  todo-56-6 close declined both the ordering and this test as kind 3, so the promotion drops the
  test with nothing lost that the contract states. It triggered the widening by ten.
- **O2. Rows already stored (watch item 3).** For v0.1.2's release notes, a suggested line: "A due
  time that v0.1.0 or v0.1.1 stored within a day of year 1 or year 9999 can still make `todo list`
  fail in some time zones. Run `TZ=UTC todo list` to find its id, then `todo rm` it." Marking it
  done does not help.
- **O3. The upper bound to the microsecond (P2-01).** The build holds §4.4's literal bound, and
  accepts `9999-12-30T23:59:59.999999Z` (probe). A bound of `…23:59:59.999999` survives every test
  and the gate. That was declined at `239d476` on the ground that the review reads the bound. It is
  read, and it is reproduced.
- **O4. `run`'s unreachable last line.**
  - The build raises `CliError(f"unknown command {args.command!r}")` where the oracle raises
    `AssertionError` (`# pragma: no cover`).
  - It is unreachable through `main`, because argparse requires one of the four commands.
  - Called directly with a forged `Namespace`, the build's line would make `main`'s caller see exit
    `1` rather than a traceback. No caller does that, so it is kind 3.
  - M2's retrospective suggests removing the line, and the contract is silent on it. No action.
- **O5. The promoted suite gains a guard (kind 4, by amendment).** The title-sort mutant P1-12
  survives the oracle's suite and is killed by the build's #22 through `main`. This was AR3-2's
  lost guard, restored as `7433311` intended.

## Mutation results

Each suite was run with `-x` and its files in ascending runtime (models, storage, CLI). The build's
suite runs on every mutant. The oracle's suite runs on every part-3 mutant, on every cover, and on
every build survivor. The gate script runs on build survivors and on the `pyproject.toml` mutants.
No kill rested on a timeout, and no mutant left a `todo.db` in the build root.

**Part 1** (the amendments `7433311` and `239d476`, and B1/B2):

| id | property (guard) | build suite | oracle / gate |
|---|---|---|---|
| P1-01 | B1 lower bound | killed, #33 `0001-01-01T23:59:59Z` | — |
| P1-02 | B1 upper bound | killed, #33 `9999-12-31T00:00:00Z` | — |
| P1-03 | lower bound is "before" (`<=`) | killed, #26 | — |
| P1-04 | upper bound is "not before" (`>`) | killed, #33 `9999-12-31T00:00:00Z` | — |
| P1-05 | no margin (todo-56-6 as built) | killed, #33 | — |
| P1-06 | naive value compared as UTC (SD01-21) | killed, #33 `0001-01-02T01:00` | — |
| P1-07 | no `OverflowError` arm | killed, #33 `9999-12-31T23:30:00-01:00` | — |
| P1-08 | no `ValueError` arm | killed, #33 `0001-01-01T00:30` | — |
| P1-09 | conversion failure given the ISO message | killed, #33 | — |
| P1-10 | parse failure given the range message | killed, #17 | — |
| P1-11 | `iso_datetime` returns the converted value (AR3-4) | killed, #26 | — |
| P1-12 | `list` sorted by title (AR3-2) | killed, #22 | oracle **survives** (O5) |
| P1-13 | `DUE` width = `len("DUE")` (SD01-22) | killed, #22 | — |
| P1-14 | validator on `created_at` only (AR3-3) | killed, #1 | oracle killed |
| P1-15 | `ensure_utc` leaves an aware value unconverted | killed, #1 | — |
| P1-16 | `<=` in `is_overdue` (AR3-3) | killed, #2 | — |
| P1-17 | explicit `now` ignored | killed, #2 | — |
| P1-18 | default `now` naive UTC wall clock | killed, #2 (fixed zone) | — |
| P1-19 | `version = "0.1.1"` (B2) | survives | oracle survives; **gate step 8 FAIL** |
| P1-20 | `pyproject.toml` in CRLF (AR3-5) | survives | oracle survives; **gate step 8 FAIL** |

**Part 2:** P2-01 (an upper bound of `…23:59:59.999999`): survives both suites and the gate.
Predicted (O3).

**Part 3 (a), drawn** (seed `56007`):

| id | pool test (todo-56-6) | property | build | oracle |
|---|---|---|---|---|
| P3a-01 | `test_closed_stdout_pipe` | no `dup2` on a closed pipe | killed, #34 | killed |
| P3a-02 | `test_due_shown_in_local_time` | `DUE` in UTC, not local | killed, #23 | killed |
| P3a-03 | `test_help_output` | `--db` metavar | killed, #31 | killed |
| P3a-04 | `test_id_guard_skips_store` | guard after the store opens | **survives**; gate PASS | killed: **differential** (O1) |
| P3a-05 | `test_invalid_due_text` | the ISO message's example | killed, #17 | killed |
| P3a-06 | `test_iso_datetime_returns_parsed` | returns a naive UTC value | killed, #23 | killed |
| P3a-07 | `test_lifecycle` | `rm`'s output | killed, #21 | killed |
| P3a-08 | `test_overdue_listing` | no `!` marker | killed, #24 | killed |
| P3a-09 | `test_unexpected_exceptions_propagate` | `main` catches `OSError` | killed, #30 | killed |
| P3a-10 | `test_datetimes_normalized_to_utc` | covered by P1-14 | killed | killed |

**Part 3 (a), widened.** By ten (seed `56008`), then in full, for 28 of 28 entries:

| id | pool test | property | build | oracle |
|---|---|---|---|---|
| W-01 | `test_default_db_in_cwd` | `DEFAULT_DB` | killed, #28 | killed |
| W-02 | `test_due_formats_accepted` | covered by P3b-05 | killed | killed |
| W-03 | `test_due_out_of_range` | covered by P1-07, P1-08 | killed | not run |
| W-04 | `test_example_table_utc` | covered by P1-13 | killed | not run |
| W-05 | `test_id_alignment` | `ID` left-aligned | killed, #21 | killed |
| W-06 | `test_id_out_of_range` | no id range guard | killed, #32 | killed |
| W-07 | `test_missing_command` | command not required | killed, #27 | killed |
| W-08 | `test_missing_id` | `done`'s no-task message | killed, #18 | killed |
| W-09 | `test_python_dash_m` | `__main__` ignores argv | killed, #29 | killed |
| W-10 | `test_unusable_database` | a second line after the database error | **survives**; gate PASS | killed: **differential** (AR4-1) |
| W-11 | `test_blank_title` | blank-title message | killed, #19 | killed |
| W-12 | `test_output_oserror_propagates` | `print` catches `OSError` | killed, #30 | killed |
| W-13 | `test_db_closed_states` | `.db` kept after an exception exit | killed, #16 | killed |
| W-14 | `test_due_times_read_back` | naive value read as UTC | killed, #1 | killed |
| W-15 | `test_package_layout` | an extra module (`util.py`) | killed, `test_package_modules` (unrequired; gate step 7 also) | killed |
| W-16 | `test_is_overdue_explicit_now_is_strict` | covered by P1-16 | killed | not run |
| W-17 | `test_blank_title_writes_no_row` | covered by P3b-01 | killed | killed |
| W-18 | `test_overdue_listing_order` | covered by P3b-02 | killed | killed |

**Part 3 (b)** (10 of todo-56-6's 21 `next_review_pool_b`, seed `56007`):

| id | pool test | property | build | oracle |
|---|---|---|---|---|
| P3b-01 | `test_empty_title_rejected` | validate before SQL | killed, #5 | killed |
| P3b-02 | `test_list_overdue` | overdue by `due_at` | killed, #12 | killed |
| P3b-03 | `test_add_list_done_rm` | done marker `x` | killed, #21 | killed |
| P3b-04 | `test_help_texts` | `done`'s help | killed, #31 | killed |
| P3b-05 | `test_due_accepted` | a date alone | killed, #26 | killed |
| P3b-06 | `test_ids_never_reused` | `AUTOINCREMENT` | killed, #6 | killed |
| P3b-07 | `test_single_writer_style_cli_uses_run_result` | the newline after the output | killed, #19 | killed |
| P3b-08 | `test_format_tasks_widths_and_empty` | `No tasks.` | killed, #19 | killed |
| P3b-09 | `test_task_is_overdue` | a done task is never overdue | killed, #2 | killed |
| P3b-10 | `test_table_example_utc` | covered by P1-12 | killed | survives (O5) |

**Follow-up:** F-01 (stored text without its fraction, the SHARED tag) is killed by both suites.

I re-verified two results by hand, outside the driver. P1-06 fails #33 at
`0001-01-02T01:00`, with `DID NOT RAISE SystemExit`. W-10 passes the build's #20 and fails the
oracle's test, `assert 2 == 1`.

**Pool names.** In the pool record, `ptests_parent/` names this review's oracle (todo-56-6, v0.1.1).
In `next_review_pool_b`, the entries carried from the previous record keep that record's prefixes:
- its `ptests_parent/` was todo-56-5's suite;
- its `ptests_oracle/` was v0.1.0's.

The property is what each entry records.

## Yield and cost

**The mutation set by part.** All runs were serial and host-direct. The mean suite run was 0.8 s,
build and oracle alike.

| part | mutants (+ covered) | suite runs | suite time | findings |
|---|---|---|---|---|
| 1 | 20 | 26 (20 build, 4 oracle, 2 gate) | 25 s | none (two closures: SD01-21, SD01-22) |
| 2 | 1 | 3 (build, oracle, gate) | 4 s | none (O3) |
| 3 (a) drawn | 9 (+1) | 19 (9 build, 9 oracle, 1 gate) | 17 s | none (O1: P3a-04, kind 3) |
| 3 (b) drawn | 9 (+1) | 18 (9 build, 9 oracle) | 12 s | none |
| 3 (a) widened | 12 (+6) | 25 (12 build, 12 oracle, 1 gate) | 19 s | **AR4-1** |
| follow-ups | 1 | 2 | 1 s | none |
| **total** | **52 (+8)** | **93** | **≈ 80 s** | 2 LOW |

**Each finding's evidence:**
- **AR4-1:** `differential` (W-10). Only the widening produced it, and a hand re-run confirmed it.
  A `read` of §6 against §7.1 #20 could have found it too.
- **AR4-2:** `probe`, from the README's exit-status line against the built CLI with a closed pipe.

**Each widening:**
- **Trigger:** P3a-04, a differential whose property has no reader (kind 3, declined at the
  todo-56-6 close).
- **First step:** widened by ten (seed `56008`), giving 7 mutants and 3 covered. The ten held a
  second differential, W-10, whose property has a reader (§6), so the widening went full.
- **Full step:** the 8 remaining entries, projected under a minute, gave 5 mutants and 3 covered.
  There was no further survivor.
- **Stop:** the pool was exhausted. Nothing is `not sampled` in pool (a). Pool (b)'s 11 undrawn
  entries are recorded as not sampled, with no widening trigger.
- **Findings only the widening produced:** AR4-1.

**Slices and method:**
- No slices: one directive, one in-place pass. Each mutant had a fresh `PYTHONPYCACHEPREFIX`, and
  `PYTHONDONTWRITEBYTECODE=1`. The original bytes were restored and sha-checked after each mutant.
- **Sanity:** the driver records both kills and survivals (P1-19 and P1-20 survive the suites and
  fail the gate), and two verdicts were re-run by hand.
- **Skipped:** the oracle's suite on part-1 and part-2 mutants that the build's suite kills, as the
  method allows (recorded `not run`). The container forms were replaced by the host-direct forms,
  per the brief.
- **Added:**
  - the gate script on every build survivor and on the two `pyproject.toml` mutants;
  - probes of `iso_datetime` over 19 inputs in six zones;
  - accepted extremes listed in ten zones (`UTC`, `Etc/GMT±…`, `America/Chicago`,
    `Pacific/Kiritimati`, `Pacific/Pago_Pago`, `Asia/Kolkata`, `Australia/Lord_Howe`,
    `Europe/London`), all exit `0`;
  - v0.1.x rows inside the margin (watch item 3);
  - closed-pipe exits for four command lines (AR4-2).
- **Working directory:** every verdict holds for the build root, the tree's canonical directory.
