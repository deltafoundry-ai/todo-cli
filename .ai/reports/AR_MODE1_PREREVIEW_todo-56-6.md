# Adversarial Review, Mode 1 (pre-build): todo-56-6

**Build:** `todo-56-6`, the second build of `todo` to run. It implements SD-01 Todo CLI as amended at
`4141bab` and corrected at `92d507f`. It was planned at satellite commit `f10a145` (plan commit
`d6ea06f`) and hand-edited at `91f530f`, so the plan source is `92d507f`. 2 milestones.

**Read:**
- the brief `REVIEW_BRIEF_todo-56-6.md`;
- SD-01's front door, contract, golden and `.architect.md`;
- `PLAN_WARNINGS_todo-56-6.md`;
- the todo-56-5 reviews (Mode 1, Mode 2), its pool record and its close packet;
- the build's `MILESTONE_1.md`, `MILESTONE_2.md`, `MILESTONE_PLAN_SD_01_Todo_CLI.md`,
  `.ai/synthesis/INDEX.md` and the two milestone prompts;
- the hand-edit `91f530f`, and todo-56-5's milestones for comparison;
- the build's coding persona;
- the oracle (`todo-56-5`, the satellite's `src/` and `tests/`);
- the satellite `README.md` and `hard-assets.toml`.

**Probes** ran host-direct with the build's `.venv/bin/python` (Python 3.15.2) on a host whose zone
is CST (`-0600`), under fixed `TZ` where it mattered. They used scratch files only:
- a scratch copy of the oracle with A1–A3 applied exactly as §4.4 states them;
- small scripts for the `ensure_utc`, argparse and SQLite limits.

Nothing in the build or the satellite was changed apart from this report.

**Reviewed:** 2026-12-15.

## Summary

The plan is sound, and the hand-edit is right:
- **The plan file and both carried sections** are byte-identical to the amended golden.
- **All 34 REQUIRED tests** reach their owners, numbered as in §7.1.
- **A1–A3** are in M2's specification as §4.4 states them.
- **Every todo-56-5 amendment** reaches the milestone that owns it.

What remains is of two kinds.

**Contract-stated behaviour that no REQUIRED test can fail on.** Three findings sit on this build's
own behaviour changes (A1–A3). Each has a negative half or a second path that a drifted build
passes with everything green:
- **`main`'s "nothing else" rule** (watch item 1). An `OSError` arm survives every test and gate
  step, and M2's synthesized text drops the scope that would argue against one.
- **A2's `OverflowError` path.** #33's naive input raises `ValueError`. An aware out-of-range
  due time raises `OverflowError`, which argparse does not catch.
- **A1's lower bound.** #32 tests only ids above the range.

To these add **the version** (watch item 3). No check reads it, and the contract's own §4.1 block
still shows `0.1.0`.

**Synthesis losses that can only fail loudly:**
- §4.1's two fixed files reach M1 as paraphrase, not text. The last plan carried them whole. Gate
  step 8 is the guard.
- Two misstatements in M2 about #22's premises. #22's table literal is the guard.

**Behavior-axis verdict (predictive): findings.** There are 6 findings against SD-01: 1 MED
(SD01-15) and 5 LOW. None blocks the build. SD01-18 is the one worth a `plan:` hand-edit before the
build runs. It is cheap, and it avoids a predictable gate FAIL.

## Answers to the brief's watch items

| # | watch item | answer |
|---|---|---|
| 1 | an `OSError` (or other) arm in `main` | **Yes, the rule needs a REQUIRED test** (SD01-15). Nothing kills an added `except OSError` around `run`, or one around the `print` in place of `BrokenPipeError`. I prototyped the two tests that would. Both pass on a contract-exact `main`. |
| 2 | #34's pipe | M2 AC 34 and the carried must-carry both say the read end is closed before the run. That is deterministic: I prototyped it on this host, and it exits `1` with empty standard error. Recorded for Mode 2: #34 kills a missing `flush=True`, a missing `os.dup2` (Python then exits `120` and prints `Exception ignored`) and a `return 0`. It does **not** kill `except OSError` in place of `except BrokenPipeError` (SD01-15). Mode 2 must still check, by reading, that the `print` is the only write to standard output. |
| 3 | the version | The tree holds `0.1.1`: `pyproject.toml`, the scaffold commit `b52b34b`, `scaffold/todo/pyproject.toml` and the satellite are all byte-identical, and `.venv` has `todo-0.1.1.dist-info`. Neither milestone states any version, so this build has no `0.1.0` to copy. No check reads the version, though, and §4.1's block holds `0.1.0` (SD01-19). |
| 4 | `pyproject.toml` as bytes | Confirmed: M1's specification lists the values with one-line arrays, under "must declare", not "exactly". `__init__.py` is worse off, because it does not exist yet and M1 gives it only as bullets (SD01-18). Gate step 8 is the guard for both. It is a loud guard: a FAIL, not a silent drift. |
| 5 | A2's boundary | Probed. For a **naive** value, `ensure_utc` raises `ValueError` at both ends, at the local-time step. For an **aware** value it raises `OverflowError` at both ends. So the far end (`9999-12-31T23:30`, naive) takes the same arm as #33, while an aware value at either end takes the `OverflowError` arm, which no test reaches (SD01-16). §4.4 has `iso_datetime` catch `ValueError` and `OverflowError` only, and the probes found no other exception type. |

## Checks that came back clean

Each was checked against the files, not taken from the plan-warnings record.

- **Plan provenance.**
  - The contract last changed at `4141bab` (13:39).
  - `d6ea06f` was planned from `f10a145` (22:59), and the synthesis files are from 23:02.
  - The golden was amended at `92d507f` (23:14:07), after the synthesis, and `91f530f` (23:14:31)
    carries that amendment.
  - `git diff f10a145 92d507f` touches only the golden and `.architect.md`.
  - `eec700e` touches only reports.

  So the synthesized specifications were made from the unamended golden. I checked that the stale
  lines did not leak into them: M2's specification says `main` must NOT catch anything but
  `CliError`, `sqlite3.Error` and `BrokenPipeError` (line 73). `OSError` appears only in the
  carried text, as "it does not catch `OSError`" (line 165).
- **The hand-edit.**
  - `MILESTONE_PLAN_SD_01_Todo_CLI.md` is byte-identical to the golden (`cmp`).
  - M1's carried section (lines 177–216) equals golden lines 12–51, and M2's (149–203) equals
    golden lines 53–107 (`diff`).
  - `git show d6ea06f:… | diff` confirms that `91f530f` changed only the two carried passages.
    M2's synthesized specification is untouched.
  - The hand-edit is backed by a golden amendment, so a re-plan reproduces it and it will not have
    to be made again.
- **REQUIRED-test arity.** §7.1 has 34 items. M1 holds #1–#16 and M2 holds #17–#34, under §7.1's
  numbers. Compared item by item after whitespace normalisation, all 34 are verbatim except four
  insertions of "(`Etc/GMT-2`)" after "In the fixed zone" (M1 #1, #2, #9, #13), all faithful to
  §5.3.
- **The golden's REQUIRED tests reach their owners' acceptance criteria.**
  - M1: #11, #10, #1 and #9, #4, #13 and #2, #3, #5, #6, #16.
  - M2: #32, #34, #19, #30, #33, #22, #23, #24, #25, #31 and #27, #28, #29.
- **Literal blocks.** I extracted and dedented each fenced block and byte-compared it:
  - the schema reaches M1;
  - the §4.4 table reaches M2;
  - `__main__.py` reaches M2;
  - §5.3's fixture reaches both M1 and M2.

  §4.1's two blocks do not reach M1 (SD01-18). Both are in M1's prompt, so the synthesis dropped
  them.
- **Other pinned literals.**
  - #11's regex reaches M1 AC 11 byte for byte.
  - These reach M2 verbatim (lines 20–21, 25, 30–31, 58–70): the `iso_datetime` message, the
    `due time out of range` message, the `--db` help, the four subcommand helps, the three argument
    helps, the `run` table, the two error lines and the `os.dup2(...)` recipe.
  - Each of the 12 `@produces` literals is present in its milestone.
- **Enumerations.**

  | item | contract | milestone |
  |---|---|---|
  | `Task` fields | 5 | M1: 5 |
  | `TaskStore` methods | 5 | M1: 5 |
  | subcommands | 4 | M2: 4 |
  | `run` table | 4 rows | M2: 4 |
  | `main`'s catches | 2 around `run`, 1 around the `print` | M2: 2 + 1 |
  | §6 anti-patterns | 11 | all 11 covered: M1 holds 6, M2 holds 7, and two (blank title, extra module) are in both |

- **The todo-56-5 amendments reach the milestones.**
  - AR2-1 is in #17 and #20, and the golden says "by equality" only for the two lines without
    `{exc}`.
  - AR2-2 is in #27 and #31.
  - AR2-3 is in #2 and #13, both in the fixed zone.
  - AR2-4, AR2-5 and AR2-6 are in M2 lines 63, 21 and 69–70.
  - AR2-7 holds four ways:
    - M2 does not mention a `__name__` guard;
    - gate step 8 compares the two §4.1 files (that step is the gate's);
    - #10 is extended;
    - #12 has its tie.
  - #27 runs after `chdir`.
  - §6's five modules are named in both milestones.
- **Self-contradiction scan.** No milestone both prescribes and prohibits the same literal. M2's
  specification and its carried text now agree on `main`'s catches. The one misstatement I found is
  SD01-20.
- **Global-section bleed.** None. Each of §4.1–§4.5 is claimed by exactly one milestone.
- **The coding persona** in the build is byte-identical to the satellite's. Its rule "assert a
  user-facing error line by equality" agrees with #18 and #19.
- **The README.** Leaving aside the exit-status line, as the brief asks, it claims nothing this
  plan's behaviour contradicts. That includes the walkthrough (gate step 3), "most overdue first"
  (`ORDER BY due_at, id`), the `--due` forms, "displayed in local time" and the layout line.

## Findings: SD-01 Todo CLI

### SD01-15 (MED): `main`'s "nothing else" has no test, and M2's specification drops the scope that argues for it

**Claim.** Three passages state the rule:
- §4.4: "`main` catches `CliError` and `sqlite3.Error` around `run`, `BrokenPipeError` around the
  `print`, and nothing else";
- §6: "`main` catching any other exception";
- the golden, since `92d507f`.

Its only carrier is #30, which patches `TaskStore.list` to raise `KeyError`.

**Mechanism.** #30 kills only a handler broad enough to catch `KeyError` (`Exception`,
`LookupError`). Two narrower drifts pass every REQUIRED test and every gate step:
- **`except (sqlite3.Error, OSError)` around `run`.** This is the promoted code's own form
  (oracle `cli.py:119`). No database path raises `OSError` (`.architect.md`, AR2-6), so the arm
  has no legitimate caller and nothing exercises it.
- **`except OSError` in place of `except BrokenPipeError` around the `print`.** `BrokenPipeError`
  is a subclass of `OSError`, so #34 passes. A disk-full or I/O error on standard output then ends
  quietly with `1` and no message, and the build has silently thrown the error away.

**M2's synthesized text pushes toward the first drift.** Line 75 reads "Runtime errors must never
emit a Python traceback; each must emit a single line starting with `todo: error: `". §6 scopes that
rule to "a runtime error of **§4.4's exit table**", and line 75 drops the scope. This is SD01-8's
class (todo-56-4), closed then by a contract edit and now re-dropped by a different synthesis run.
Read without its scope, the line argues for catching an `OSError` from the store. The carried text
governs and says "nothing else", and line 73 agrees, so this build will probably comply. A rebuild
whose synthesis keeps line 75 and loses line 73 has no test to stop it.

**Why MED, not LOW.** It is the negative half of this build's own behaviour change (A3). The drift
it forbids is the exact shape of the promoted code. The rule is now restated in three places and
checked in none.

**Recommendation.** Both tests pass on a contract-exact `main` (prototyped):
- **Parametrize #30** over `KeyError` and an `OSError` (`PermissionError(errno.EACCES, …)`): `main`
  re-raises each one.
- **Add a REQUIRED test for the `print`'s arm.**
  - Standard output is a stream whose `write` raises `OSError(errno.ENOSPC, …)` and whose
    `fileno()` returns a temporary file's descriptor, so that a wrong `os.dup2` is harmless.
  - `main(["--db", db, "list"])` must raise `OSError` with `errno == ENOSPC`.
  - Assert the errno. An unasserted `pytest.raises(OSError)` also passes on the drift, because
    `os.dup2` on a fake stream raises `UnsupportedOperation`, itself an `OSError`.
- **Optionally,** a `BrokenPipeError` raised by `TaskStore.list` must propagate. This pins
  "`BrokenPipeError` around the `print`", not around `run`.
- **Hand-edit M2 line 75** to add "of §4.4's exit table". Because planner rules do not carry,
  consider also having the golden's M2 must-carry quote §6's scoped wording.

**Ring:** isolation.

### SD01-16 (LOW): A2's `OverflowError` path is unguarded, and a drift there ends in a traceback

**Claim.** §4.4 has `iso_datetime` refuse a value when `ensure_utc` "raises `ValueError` or
`OverflowError`". #33 reaches only the `ValueError` path.

**Mechanism.** Probed on Python 3.15.2 under `Etc/GMT-2`, `Etc/GMT+2`, `UTC` and CST:

| input | `ensure_utc` raises | at the step |
|---|---|---|
| `0001-01-01T00:30` (#33), and any naive value on 0001-01-01 | `ValueError: year must be in 1..9999, not 0` | `astimezone()` (local) |
| `9999-12-31T23:30`, and any naive value on 9999-12-31 | `ValueError: … not 10000` | `astimezone()` (local) |
| `0001-01-01T00:30:00+02:00` | `OverflowError: date value out of range` | `astimezone(utc)` |
| `9999-12-31T23:30:00-01:00` | `OverflowError: date value out of range` | `astimezone(utc)` |

argparse catches `ArgumentTypeError`, `TypeError` and `ValueError` from a `type=` function, and
lets `OverflowError` through (probed). `parse_arguments` runs outside `main`'s `try`.

So a build whose `iso_datetime` catches only `ValueError` from `ensure_utc` passes #33, #26 and
every gate step. Then `todo add x --due 9999-12-31T23:30:00-01:00` ends in an `OverflowError`
traceback. That is the anti-pattern A2 removed, now with a different input.

This also answers the brief's question about the far end. A naive value past `9999-12-31` in UTC
takes the same `ValueError` arm as #33, so it needs no case of its own. An aware value at either
end needs one.

**Recommendation.** Add a case to #33 that holds in any zone:
- `main(["--db", db, "add", "x", "--due", "9999-12-31T23:30:00-01:00"])` raises `SystemExit(2)`;
- standard error contains `due time out of range: '9999-12-31T23:30:00-01:00'`;
- `list` then prints `No tasks.`

This passes on a contract-exact `iso_datetime` (prototyped). One case covers both the far end and
the `OverflowError` arm.

**Ring:** isolation.

### SD01-17 (LOW): A1's lower bound is unguarded, and #32's third case cannot fail

**Claim.** §4.4 states the range by value, from `-2**63` to `2**63 - 1`. #32 and gate step 4 test
only ids above it.

**Mechanism.**
- **Ids below the range.**
  - `todo done -9223372036854775809` parses: argparse treats a negative number as a positional
    when the parser defines no option that looks like one (probed).
  - SQLite raises `OverflowError` on that value (probed).
  - So a guard written `if args.id > 2**63 - 1` passes #32 and the gate, and that command ends in a
    traceback, against §6.
- **#32's third case,** `done 9223372036854775807` returns `1`. It produces the same line whether
  the guard fires or the store returns `None`, so it cannot tell an off-by-one guard from a correct
  one. It proves only that SQLite accepts its maximum, and it does. The case is harmless, but its
  "the same line for its id" suggests a boundary check that it does not make.

**Recommendation.** Add `rm -9223372036854775809` to #32 (exit `1`, standard error exactly
`todo: error: no task with id -9223372036854775809\n`; prototyped). A real boundary test would need
a row with id `2**63 - 1`. No caller can make one through the command line, so I do not recommend
it.

**Ring:** isolation.

### SD01-19 (LOW): No check reads the version, and §4.1's block carries a stale `0.1.0`

**Claim.** A5 depends on `pyproject.toml` keeping `0.1.1`. Nothing verifies it.

**Mechanism.**
- **Gate step 8 accepts any version line.** Step 6 compares `__version__` with the installed
  metadata, two values that both derive from the file. A build that writes `0.1.0` passes both.
- **The contract's block has the stale value.** §4.1's block is introduced as "exactly this, with
  `version` left at the value the tree already holds", and it shows `version = "0.1.0"`. The tree
  and the release are at `0.1.1` (`f10a145`).
- **The last plan carried that block whole.** todo-56-5's M1 told its coder to "maintain
  `pyproject.toml` with the exact configuration specified in Contract §4.1", above the block with
  its `0.1.0`. `0.1.0` was correct then. On a re-plan that carries the block again, it is the
  value that reverts this release, with every check green.
- **This plan does not carry it.** No version appears anywhere in either milestone, so this build
  is unlikely to drift (watch item 3).

`hard-assets.toml` tells the architect to bump the version in two places, the satellite and
`scaffold/todo/pyproject.toml`. The contract block is a third copy that its reason line does not
name.

**Recommendation.**
- **Gate step 8:** compare `pyproject.toml` byte for byte with its copy at the build's first
  commit (`git show <scaffold commit>:pyproject.toml`, or `scaffold/todo/pyproject.toml` in the
  build tree), version included. That is exactly what "kept as the tree holds it" means, and it
  makes any rewrite FAIL.
- **§4.1's block:** keep it at the release's version, and add the contract to the bump instruction
  in `hard-assets.toml`. Or show the version line in a form that cannot be copied as a value.

**Ring:** isolation.

### SD01-18 (LOW): §4.1's two fixed files reach M1 only as paraphrase; gate step 8 will catch a miss

**Claim.** §4.1 gives `pyproject.toml` and `src/todo/__init__.py` as "exactly this". M1 does not
hold either block:
- M1 line 16 lists `pyproject.toml`'s values, under "must declare", with one-line arrays.
- M1 lines 28–30 give `__init__.py` as two bullets, with no layout.

M1's carried text says "exactly as §4.1 gives it", and M1's coder cannot read §4.1. Both blocks are
in `MILESTONE_1.prompt.md`, so the synthesis dropped them. todo-56-5's M1 carried them.

**Mechanism.**
- **`pyproject.toml`** is already exact in the tree, so the only risk is a coder who "declares" it
  again in the listed form. One-line arrays FAIL gate step 8.
- **`__init__.py` does not exist** (`src/` holds only the egg-info), so M1's coder must write it
  from the bullets. Two forms fail gate step 8:
  - another blank-line layout;
  - the common `try: … except PackageNotFoundError:` fallback.

  "Must contain exactly" makes either one unlikely, but not impossible.

Either way the miss is loud: a gate FAIL and a rework, not a silent drift.

**Recommendation.**
- **Before the build,** a `plan:` hand-edit in M1's specification:
  - insert §4.1's `__init__.py` block verbatim;
  - replace line 16's list with "leave `pyproject.toml` exactly as the tree holds it; do not
    rewrite it".

  Do not insert the `pyproject.toml` block, which would bring the stale `0.1.0` (SD01-19).
- **In the golden:** carry the five-line `__init__.py` block in M1's must-carry, so that every
  plan's carried text holds it. Planner rules do not carry, but literals do. Without a golden edit,
  the hand-edit has to be made again on every plan.

**Ring:** isolation.

### SD01-20 (LOW): M2 misstates two premises of #22

**Claim.** Two lines of M2's synthesized specification contradict the contract on the test of
§4.4's example:
- **Line 46** describes the example as "task 1 overdue/undone". §4.4's task 1 is due `2030-01-31`
  and not done. The table shows a blank `S` cell, and an overdue task would show `!`.
- **Line 103** says tests of local time "must use the fixed zone fixture", hard-coded to
  `Etc/GMT-2`. #22 runs in `UTC`, and §5.3 says the zone is "`UTC` where a test says so". M2 never
  states that clause. Its carried text does generalise it: `monkeypatch.setenv("TZ", …)`.

**Mechanism.** Either misreading makes #22's test fail against the table literal: an `!` in task
1's row, or `19:00` in place of `17:00`. So the coder corrects it during the build, and no rebuild
can drift on it silently. The cost is a wasted iteration.

**Recommendation.** If the build is hand-edited for SD01-18, also fix M2 line 46 ("task 1 due
2030-01-31T17:00, not done") and line 103 ("`Etc/GMT-2`, or `UTC` where a test says so"). No
contract change is needed.

**Ring:** isolation.

## Observations (not findings)

- **CPython refuses any naive value on 0001-01-01 or 9999-12-31, in every zone,** `UTC` included.
  The local-time step probes a day either side. So `todo add x --due 9999-12-31` is refused as
  "out of range" even under `TZ=UTC`, where its UTC value exists. §4.4 defines the refusal by what
  `ensure_utc` raises, and "before year 1 or after year 9999 in UTC" is only its example, so a build
  that refuses these values is right. One consequence for #33: the fixed zone is not what puts
  `0001-01-01T00:30` out of range. Any zone would. The test is still host-independent, as
  `.architect.md` intends.
- **The order of A1's guard and the store's opening is a silence.** It is visible only for a
  command that is wrong twice, such as `--db nope/x.db done 99999999999999999999`, which gives
  either "no task" or "cannot use database". The same order decides whether
  `done 99999999999999999999` in an empty directory creates `todo.db`. No caller reads either
  difference: kind 3.
- **`%Y` pads years below 1000 on this host** (`0005-…`). A platform that does not pad would break
  §4.3's stored form for such a due time. That is out of scope here, but worth knowing if the suite
  ever runs on Linux.

## Predictions for Mode 2

**Amendable declarations.** I expect at most one: M1 may declare that the exact text of
`__init__.py` is unstated (SD01-18), unless the plan is hand-edited first. I expect no
declarations on A1–A3, because M2's specification states each of them completely.

**The interior row.** Do not report the placeholder `id` that `add` uses for its validating `Task`
(declined as interior at todo-56-4). M1 line 92 says `id=0`, as the oracle has it.

**Guards Mode 2 should mutate.**

Part 1 covers the amendments since todo-56-5. Part 2 covers the value that the hand-edit `91f530f`
restores, and the watch items. Both columns are predictions until a mutant runs.

| part | guard | mutant | prediction |
|---|---|---|---|
| 1 | A1 range check | remove it | killed by #32 (`OverflowError` traceback) |
| 1 | A1 lower bound | `args.id > 2**63 - 1` only | **survives** (SD01-17) |
| 1 | A2 refusal | `iso_datetime` without the `ensure_utc` check | killed by #33 (title message) |
| 1 | A2 `OverflowError` arm | catch `ValueError` only | **survives**; probe `--due 9999-12-31T23:30:00-01:00` for the traceback (SD01-16) |
| 1 | A2 `ValueError` arm | catch `OverflowError` only | killed by #33 (argparse's generic message) |
| 1 | A3 `flush=True` | drop it | killed by #34 (exit 120, `Exception ignored`) |
| 1 | A3 `os.dup2` | drop it | killed by #34 |
| 1 | A3 return code | `return 0` on `BrokenPipeError` | killed by #34 |
| 1 | A3 `print` in the database `try` | `print(asyncio.run(run(args)))` with only `CliError` and `sqlite3.Error` caught | killed by #34 (traceback) |
| 1 | A5 version | `version = "0.1.0"` | **survives** every check, gate step 8 included (SD01-19) |
| 1 | #17 | drop the `(example: …)` suffix | killed |
| 1 | #20 | drop the `!r`, or the `: ` separator | killed |
| 1 | #27, #31 | drop `prog=`, or any of the three `metavar=` | killed |
| 1 | #2, #13 | todo-56-5's P1-13 and P1-14 (local wall time labelled UTC), run under `TZ=UTC` | killed on any host |
| 1 | #10 | `<=` in SQL; `<=` in `is_overdue`; `now` formatted without `ensure_utc` | killed |
| 1 | #12 | `ORDER BY due_at` without `id` | killed only if SQLite's order for the tie is not already by id; record whether the mutant is equivalent |
| 1 | gate step 8 | edit one byte of `__init__.py`; drop `addopts` from `pyproject.toml` | killed by gate step 8 only |
| 1 | gate step 7 (§6) | add `src/todo/fmt.py` | killed by gate step 7 only |
| 2 | "nothing else" around `run` (`91f530f`) | `except (sqlite3.Error, OSError)` | **survives** (SD01-15) |
| 2 | "nothing else" around the `print` | `except OSError` in place of `except BrokenPipeError` | **survives** (SD01-15) |
| 2 | catch-all | `except Exception` in `main` | killed by #30 (sanity) |
| 2 | `SystemExit` | `main` catches `SystemExit` | killed by #17 and #27 (sanity) |

**Read in Mode 2, not mutated:**
- the build's `pyproject.toml` holds `0.1.1`;
- `__init__.py` is byte-identical to §4.1;
- the `print` is the only write to standard output;
- #34's read end is closed before the run;
- whether `cli.py` keeps the `__name__` guard (A4). Grade it by kind. It is not by itself a
  departure.

## Watch items carried forward

| item | status |
|---|---|
| SD01-12 §5.3's mechanism not held by M2 | contract edited (`4141bab`). The fixture block, teardown order included, reaches M1 and M2 byte for byte. Mode 2 confirms by reading the fixtures; there is nothing to mutate |
| AR2-1 error texts checked in part | contract edited (#17, #20); reaches M2 verbatim; awaiting mutant proof |
| AR2-2 `prog`, metavars | contract edited (#27, #31); reaches M2; awaiting mutant proof |
| AR2-3 default `now` host-dependent | contract edited (#2, #13 in the fixed zone); reaches M1; awaiting mutant proof under `TZ=UTC` |
| AR2-4 id out of range | contract edited (§4.4, #32); reaches M2 line 63. **Partly open:** lower bound (SD01-17) |
| AR2-5 due time out of range | contract edited (§4.4, #33); reaches M2 line 21. **Partly open:** `OverflowError` path (SD01-16) |
| AR2-6 broken pipe | contract edited (§4.4, #34); reaches M2 lines 69–70. **Partly open:** "nothing else" (SD01-15) |
| AR2-7 guard, §4.1 files, strict `<`, offset `now` | contract edited (§4.5, gate step 8, #10). Gate step 8 is **partly open**: the version (SD01-19) |
| Observations: tie order, #27's working directory, §6's five modules | contract edited (#12, #27, §6); reach their milestones; awaiting mutant proof (#12) and a read of the test (#27) |
| PLAN_WARNINGS watch item: M1 rewriting `pyproject.toml` | agreed, and widened to `__init__.py` (SD01-18) |
| SD01-15 to SD01-20 (new) | still-predicted |

**Behavior-axis verdict (predictive): findings.** 1 MED (SD01-15), 5 LOW (SD01-16 to SD01-20), all
candidate amendments, none blocking.
