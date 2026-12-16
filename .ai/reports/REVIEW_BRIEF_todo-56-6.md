# Review brief — todo-56-6

For the Adversarial Reviewer, both modes. Where this brief is silent, your persona holds.

## Why this build exists

`todo-56-6` implements **SD-01 Todo CLI** as amended at the todo-56-5 close packet (`4141bab`),
corrected at `92d507f`, and amended after this build's pre-review at `37a2070`. It is the second build of `todo` to run, and its release is to be
**v0.1.1**. It has 2 milestones:

| milestone | covers | writes | §7.1 tests |
|---|---|---|---|
| M1 — Package, Model and Storage | contract §4.1, §4.2, §4.3 | `pyproject.toml` (kept as the tree holds it), `src/todo/__init__.py`, `models.py`, `storage.py`; `tests/test_models.py`, `tests/test_storage.py` | #1–#16 |
| M2 — Command-Line Interface | contract §4.4, §4.5 | `src/todo/cli.py`, `__main__.py`; `tests/test_cli.py` | #17–#34 |

**The plan's commits:**
- the plan commit `d6ea06f`, made from this repository's `f10a145`;
- the `plan:` hand-edit `91f530f`, made before the pre-review. It carries `92d507f` into M2's
  carried text (see "The plan's warnings" below);
- the `plan:` hand-edit `db722d9`, made after the pre-review. It carries `37a2070` (see "After the
  pre-review" below).

So the plan source is `37a2070`. An earlier plan of the same name was made from `388453f`,
superseded before it ran, and moved out of `data/`. It is not this build.

## What changed since the last promoted build

The last promoted build is **`todo-56-5`**: promotion commit `df3afa9`, released as **v0.1.0**
(`4cf9a12`). This repository's `src/` and `tests/` are that build's, unchanged since.

**The directive.** SD-01 was amended at `4141bab`, then at `92d507f` and `37a2070`. `.architect.md` holds the
reasons and the finding-to-amendment map. §7.1 grows from 31 to 34 tests, §7.2 from 7 to 8 steps,
and the contract carries 12 `@produces` tags.

**Deliberate departures from the promoted code**, each decided by the Operator:

| # | departure from `todo-56-5` | contract |
|---|---|---|
| A1 | `done`/`rm` with an id outside `-2**63`…`2**63 - 1` is `no task with id …`, exit 1 (was an `OverflowError` traceback) | §4.4, #32, gate step 4 |
| A2 | a due time `ensure_utc` cannot convert is refused by `iso_datetime`: exit 2, `due time out of range: '…'` (was exit 1, `title must not be empty`) | §4.4, #33 |
| A3 | `main` prints with `print(output, flush=True)` outside the database `try`; a `BrokenPipeError` points standard output at the null device and returns 1 quietly; the `OSError` arm is gone (was `except (sqlite3.Error, OSError)`, which reported a broken pipe as a database error) | §4.4, #34 |
| A4 | `cli.py`'s `if __name__ == "__main__"` guard is no longer prescribed. Its presence or absence is not by itself a departure from the contract; grade it by kind | §4.5 |
| A5 | `pyproject.toml`'s `version` is `0.1.1` (`f10a145`), set in the tree before the build. §4.1 keeps it as the tree holds it | §4.1, gate step 8 |

**Tightened tests, no change in behaviour** (`4141bab`):
- whole error texts (#17, #20);
- `prog` and metavars (#27, #31);
- the default `now` in the fixed zone (#2, #13);
- §5.3's fixture with its teardown order;
- strict `<` and an offset `now` (#10);
- the overdue tie order (#12);
- #27 away from the build root;
- §6 naming the five modules;
- gate step 8 byte-comparing `pyproject.toml` (any version) and `__init__.py` with §4.1.

**The README** still describes v0.1.0. Its exit-status line will gain a closed standard output
(1) and an out-of-range due time (2) when this build is promoted (the todo-56-5 close packet, "For
the release"). Do not report that line against the build. Do report any other README claim that the
build contradicts.

## The plan's warnings

`PLAN_WARNINGS_todo-56-6.md` records the five detectors' replay: none warned, before or after the
hand-edit. It also records a defect found by reading:
- **The defect.** The golden still said `main` catches `OSError` and runs
  `print(asyncio.run(run(args)))`, against §4.4. M2's carried text, which governs, held both lines.
- **Its disposition.** The golden was amended at `92d507f`, and `91f530f` replaced the two
  passages. M2's carried text is now byte-identical to what the planner appends from the amended
  golden. **Mode 1: read `91f530f` as part of the plan.**

## After the pre-review

`AR_MODE1_PREREVIEW_todo-56-6.md` found SD01-15 (MED) and SD01-16 to SD01-20 (LOW). The Operator
had them amended before the build. `.architect.md` maps each one to its amendment:

| finding | amendment (`37a2070`) and plan edit (`db722d9`) |
|---|---|
| SD01-15 "nothing else" untested | #30 adds `PermissionError` and `BrokenPipeError` raised by `TaskStore.list`, and an `ENOSPC` `OSError` raised by the `print`, errno asserted; M2's runtime-error line is scoped to what `main` catches |
| SD01-16 A2's `OverflowError` path | #33 adds `9999-12-31T23:30:00-01:00` |
| SD01-17 A1's lower bound | #32 adds `rm -9223372036854775809` |
| SD01-18 §4.1's files paraphrased | M1 holds `__init__.py`'s block and leaves `pyproject.toml` byte for byte; the golden carries both |
| SD01-19 version unread | gate step 8 compares `pyproject.toml` with the build's first commit, version included; §4.1 shows `version = "…"` |
| SD01-20 #22's premises | M2's example and fixture lines restated as the contract has them |

The new cases were prototyped against a contract-exact scratch copy, and each fails on the drift it
targets. **Mode 2 proves them on the build:** these guards are part 1 of your mutation set, and
the pre-review's prediction table names their mutants. The predicted survivors (the lower bound,
the `OverflowError` arm, the two "nothing else" drifts and the version) should now be killed.
Report any that is not.

## Watch items

Items 1, 3, 4 and 5 below were taken up by the pre-review and are now amended (above). They stay
listed so that Mode 2 confirms them on the build.

Your persona's mutation set includes the guard of every amendment since todo-56-5 (part 1). Beyond
that:

1. **An `OSError` (or any other) arm in `main`.** §4.4 says `main` catches "nothing else", but #30
   (a `KeyError`) does not kill an added `except OSError`. Neither does any gate step. The golden
   carries the rule since `92d507f`, but no test does. Read `main`. Mutate it to add the arm, and
   say whether the rule needs a REQUIRED test.
2. **#34's pipe.** Its result must not depend on timing or the host's pipe size: the read end
   is closed before the run. Check that the test does that, and that `main`'s `print` is the only
   write to standard output.
3. **The version.** Gate step 8 accepts any version, so a build that wrote `0.1.0` would pass it.
   Check that the build's `pyproject.toml` holds `0.1.1`.
4. **`pyproject.toml` as bytes.** M1's specification lists §4.1's values with one-line arrays.
   Its carried text says "exactly as §4.1 gives it". Gate step 8 is the guard.
5. **A2's boundary.** #33 uses `0001-01-01T00:30` in `Etc/GMT-2`. Check the other end too (a
   value past `9999-12-31` in UTC) by reading `iso_datetime`, and check which exceptions it catches.

## The oracle

Your persona's rule holds from this build on: **the oracle is the promoted code, `todo-56-5`**.
That is this repository's `src/` and `tests/`, or the tag `v0.1.0`.
- Where the contract states a value, the contract governs.
- Where the contract is silent, compare with `todo-56-5`, graded by kind.
- Where they disagree, the departure is one of A1–A5 or a finding against the directive.
- **The oracle's suite** is this repository's `tests/` (34 test functions in three files). Copy
  it beside the build's suite as `ptests_parent/`, and triage each failure against A1–A5 before you
  count it.
- **Part 3 (a)** draws from those tests whose names the build does not define.
- **Part 3 (b)** is `next_review_pool_b` in `AR_MODE2_POOL_todo-56-5.json`, 10 entries. Its
  entries name tests of `v0-one-shot`'s suite (`ptests_oracle/`), the oracle then. Mutate the
  property each guarded, and judge it with this review's oracle.

## The environment: host-direct

- There is no container, no Docker and no Poetry. Each tree has its own `.venv/`, the package
  installed editable with its `dev` extra.
- Run everything from the **build root**, `<framework>/data/todo-56-6`: `.venv/bin/pytest`,
  `.venv/bin/python`, `.venv/bin/todo`. Never the system `python`. Never run from this
  repository's root: it has its own `.venv/` and `src/`, and returns green output for the wrong tree.
- Give every command its standard input (`< /dev/null`) and a timeout. #34 and any mutant of
  `main`'s printing need a real pipe, not `/dev/null`, on standard output.
- Due times show in local time. Run anything that compares them under a fixed `TZ`: `UTC` for
  §4.4's example and the gate's walkthrough, `Etc/GMT-2` for §5.3's fixed zone. The host's zone is
  CST (`-0600`). Record it beside any mutant of `ensure_utc` or the default `now`.
- **Mutation** (Mode 2) works on `src/todo/` in the build root. Run a mutant's suites one after
  the other. Run with `PYTHONDONTWRITEBYTECODE=1`, or clear `__pycache__` between mutants. Two
  rewrites of a module within one second can otherwise run the previous mutant's bytecode: the
  architect's prototype hit this, and got a verdict for the wrong mutant.

## Where things are

| what | where |
|---|---|
| the directive | `<checkout>/.ai/_directives/SD_01_Todo_CLI.md` (front door), `.contract.md`, `.golden.md`; its history and the finding-to-amendment map in `.architect.md` |
| the plan | `<framework>/data/todo-56-6/.ai/milestones/MILESTONE_1.md`, `MILESTONE_2.md`, `MILESTONE_PLAN_SD_01_Todo_CLI.md`; synthesis prompts in `.ai/synthesis/`; the hand-edit `91f530f` |
| the plan-warnings record | `<checkout>/.ai/reports/PLAN_WARNINGS_todo-56-6.md` |
| the last build's reviews and close | `<checkout>/.ai/reports/AR_MODE1_PREREVIEW_todo-56-5.md`, `AR_MODE2_BUILDREVIEW_todo-56-5.md`, `AR_MODE2_POOL_todo-56-5.json`, `CLOSE_PACKET_todo-56-5.md` |
| the gate (Mode 2) | contract §7.2, 8 steps (step 8 as amended at `37a2070`); the script `scripts/verify_sd_01_todo_cli.py` in the build and the report `<checkout>/.ai/reports/GATE_SD_01_Todo_CLI_todo-56-6.md`, both written after the build |
| the anchor record (Mode 2) | `deltactl eval anchors --directive SD_01_Todo_CLI --build todo-56-6 --directives-dir .ai/_directives`; 12 `@produces` tags |
| your reports | `<checkout>/.ai/reports/AR_MODE1_PREREVIEW_todo-56-6.md`, `AR_MODE2_BUILDREVIEW_todo-56-6.md`, `AR_MODE2_POOL_todo-56-6.json` |

## What does not apply here

- **The interface catalogue** (`INTERFACE_CONTRACTS.md`, `C-NNN`) and **cross-directive interface
  checks**: there is one directive, and it declares no interface with the framework.
- **The agile-leaf ledger**: this repository keeps none. No commit has changed the application
  outside a build. The version bump `f10a145` changed only `pyproject.toml`'s version, in this
  repository and in its build template.
- **The module-logger check** (`grep -c "logger\."`, parent against build): the application
  prescribes no logging, and the promoted code has none.
- **`FRAMEWORK_DISCIPLINE.md` and `FRAMEWORK_ARCHITECT.md`** references: read them as context only.
  This repository's Project Architect writes this brief and reads your report in its close packet.
- **Container paths and commands** (`/app`, `docker compose exec`, `modules/*/tests`,
  `modules/*/ptests_parent`): use the host-direct forms above, with `ptests_parent/` at the build
  root.
