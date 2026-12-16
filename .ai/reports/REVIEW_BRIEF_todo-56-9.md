# Review brief — todo-56-9

For the Adversarial Reviewer, both modes. Where this brief is silent, your persona holds.

## Why this build exists

`todo-56-9` implements **SD-01 Todo CLI** as amended at the todo-56-8 close packet (`6d90912`). It
is the fifth build of `todo` to run, and its release is to be **v0.1.4**. It has 2 milestones:

| milestone | covers | writes | §7.1 tests |
|---|---|---|---|
| M1 — Package, Model and Storage | contract §4.1, §4.2, §4.3 | `pyproject.toml` (kept as the tree holds it), `src/todo/__init__.py`, `models.py`, `storage.py`; `tests/test_models.py`, `tests/test_storage.py` | #1–#16 |
| M2 — Command-Line Interface | contract §4.4, §4.5 | `src/todo/cli.py`, `__main__.py`; `tests/test_cli.py` | #17–#34 |

**The plan commit** is `f0d2374`, made from this repository's `35d1083`, whose directive is the one
`6d90912` left (`35d1083` changed only the version). There is no hand edit, so the plan source is
`35d1083`.

## What changed since the last promoted build

The last promoted build is **`todo-56-8`**: promotion commit `a81f6eb`, released as **v0.1.3**
(`3611cc4`). This repository's `src/` and `tests/` are that build's. Since then, only the version
(`35d1083`) has changed outside the directive.

**The directive.** SD-01 was amended once, at `6d90912`, from todo-56-8's build review (your AR5-1
and AR5-2). `.architect.md` holds the reasons. §7.1 keeps 34 tests and §7.2 keeps 8 steps,
unchanged. The contract carries 12 `@produces` tags.

**Deliberate departures from the promoted code**, each decided by the Operator:

| # | departure from `todo-56-8` | contract |
|---|---|---|
| C1 | when opening the connection fails, `TaskStore.__aenter__` re-raises only after that connection's `aiosqlite` worker thread has ended, joined off the event loop. On Linux, an unusable `--db` no longer adds a thread traceback (`RuntimeError: Event loop is closed`) after the one error line. v0.1.3 ships that traceback as a known issue | §4.3, #16 |
| C2 | `pyproject.toml`'s `version` is `0.1.4` (`35d1083`), set in the tree before the build | §4.1, gate step 8 |

**Tightened tests, no change in behaviour:** #18 adds that `CliError` is a subclass of `Exception`
(AR5-2).

**The cost the Operator accepted.** C1's rule and #16 name aiosqlite internals:
`Connection._thread`, `aiosqlite.core._connection_worker_thread` and the worker queue's `get`.
`pyproject.toml` asks only `aiosqlite>=0.19`. The build's `.venv` has aiosqlite 0.22.1.

The architect prototyped both on scratch copies of todo-56-8:
- **C1:** with the join, 0 of 200 runs of `todo --db nope/x.db list` in `python:3.12-slim` printed
  more than one line of standard error; without it, 17 of 200. #16's forced-race property, written
  as a storage test, fails on todo-56-8 on this host and on `python:3.12-slim`, and passes with the
  join on both.
- **#18:** your `CliError(BaseException)` mutant passed all 56 of todo-56-8's tests.

**Mode 2 proves them on the build:** they are part 1 of your mutation set.

**The README** says `1` covers "an unusable database file". The exit status was `1` with the
traceback too, so C1 changes no README claim. Report any README claim the build contradicts.

## The plan's warnings

`PLAN_WARNINGS_todo-56-9.md` records the five detectors' replay: **no warnings.** The plan file is
the golden, and both carried sections are what `_carry_appendices` produces.
- **Restated criteria:** three acceptance criteria are restated rather than verbatim (#1, #22,
  #23), and the record lists each. **Mode 1:** say whether any restatement narrows what §7.1
  asserts.
- **One widening:** M1's rule covers a failure when "opening the connection **or initializing**",
  where §4.3 names only the open. The record accepts it. **Mode 1:** say whether you agree.

## Watch items

Your persona's mutation set includes the guard of every amendment since todo-56-8 (part 1). Beyond
that:

1. **C1's join.** Read `__aenter__`.
   - Check that the join comes after every way the open can fail, `BaseException` included, and
     that the original error is what propagates.
   - Check that it runs off the event loop. A bare `thread.join()` on the loop would pass #16 but
     block the loop.
   - Check that its timeout is finite.
   - Mutants for part 1: no join, `join(0)`, a join before the error is known, and a join on the
     success path only. Say which ones #16 kills.
2. **#16's isolation.** #16 asserts that no thread but the main thread is alive.
   - Run it alone, in the full suite, and in reverse or random order if a plugin is at hand, several
     times each. Say whether a thread left by another test (an unclosed store, `pytest-timeout`)
     can make it fail.
   - Check that the patch of `_connection_worker_thread` is undone after the test.
3. **M1's widening.** On a failure after the connection opens (a file that is not a database), the
   build must still return `1` with one line of standard error, and must not hang. Check that the
   build doesn't close the connection twice, or join a thread that is never started.
4. **Linux (optional probe).** If Docker and PyPI are at hand, run the build's suite and a
   200-run loop of `todo --db nope/x.db list` in `python:3.12-slim`. Count the runs whose standard
   error holds more than one line: the architect saw 17 of 200 on todo-56-8. This is a probe, not
   a gate step.
5. **#18.** Check that the build's test asserts `issubclass(CliError, Exception)`, or an
   equivalent, and kills `CliError(BaseException)`.
6. **The version.** Check that the build's `pyproject.toml` holds `0.1.4` and is byte-identical to
   its copy in the build's first commit.

## The oracle

**The oracle is the promoted code, `todo-56-8`**: this repository's `src/` and `tests/`, or the
tag `v0.1.3`.
- Where the contract states a value, the contract governs.
- Where the contract is silent, compare with `todo-56-8`, graded by kind.
- Where they disagree, the departure is C1, C2 or a finding against the directive.
- **The oracle's suite** is this repository's `tests/` (37 test functions in three files, 56
  cases). Copy it beside the build's suite as `ptests_parent/`, and triage each failure against C1
  and C2 before you count it. **No failure is expected:** C1 changes no outcome that the oracle's
  suite checks.
- **Part 3 (a)** draws from those oracle tests whose names the build does not define.
- **Part 3 (b)** is `next_review_pool_b` in `AR_MODE2_POOL_todo-56-8.json`, 38 entries. Mutate the
  property each guarded, and judge it with this review's oracle.

## The environment: host-direct

- There is no container, no Docker and no Poetry in the method. Each tree has its own `.venv/`,
  the package installed editable with its `dev` extra. (Watch item 4's probe is the one exception,
  and optional.)
- Run everything from the **build root**, `<framework>/data/todo-56-9`: `.venv/bin/pytest`,
  `.venv/bin/python`, `.venv/bin/todo`. Never the system `python`. Never run from this
  repository's root: it has its own `.venv/` and `src/`, and returns green output for the wrong tree.
- Give every command its standard input (`< /dev/null`) and a timeout. #34 and any mutant of
  `main`'s printing need a real pipe, not `/dev/null`, on standard output.
- Due times show in local time. Run anything that compares them under a fixed `TZ`: `UTC` for
  §4.4's example, #22 and the gate's walkthrough, `Etc/GMT-2` for §5.3's fixed zone. The host's
  zone is CST (`-0600`). Record it beside any mutant of `ensure_utc`, `iso_datetime`'s bounds or the
  default `now`.
- **Mutation** (Mode 2) works on `src/todo/` in the build root. Run a mutant's suites one after
  the other. Run with `PYTHONDONTWRITEBYTECODE=1`, or clear `__pycache__` between mutants.
- This repository's root holds a `todo.db` the Operator made by hand. It is not a build artifact;
  leave it alone.

## Where things are

| what | where |
|---|---|
| the directive | `<checkout>/.ai/_directives/SD_01_Todo_CLI.md` (front door), `.contract.md`, `.golden.md`; its history in `.architect.md` |
| the plan | `<framework>/data/todo-56-9/.ai/milestones/MILESTONE_1.md`, `MILESTONE_2.md`, `MILESTONE_PLAN_SD_01_Todo_CLI.md`; synthesis prompts in `.ai/synthesis/` |
| the plan-warnings record | `<checkout>/.ai/reports/PLAN_WARNINGS_todo-56-9.md` |
| the last build's reviews and close | `<checkout>/.ai/reports/AR_MODE1_PREREVIEW_todo-56-8.md`, `AR_MODE2_BUILDREVIEW_todo-56-8.md`, `AR_MODE2_POOL_todo-56-8.json`, `CLOSE_PACKET_todo-56-8.md` |
| the gate (Mode 2) | contract §7.2, 8 steps, unchanged since todo-56-8; the script `scripts/verify_sd_01_todo_cli.py` in the build and the report `<checkout>/.ai/reports/GATE_SD_01_Todo_CLI_todo-56-9.md`, both written after the build |
| the anchor record (Mode 2) | `deltactl eval anchors --directive SD_01_Todo_CLI --build todo-56-9 --directives-dir .ai/_directives`; 12 `@produces` tags |
| your reports | `<checkout>/.ai/reports/AR_MODE1_PREREVIEW_todo-56-9.md`, `AR_MODE2_BUILDREVIEW_todo-56-9.md`, `AR_MODE2_POOL_todo-56-9.json` |

## What does not apply here

- **The interface catalogue** (`INTERFACE_CONTRACTS.md`, `C-NNN`) and **cross-directive interface
  checks**: there is one directive, and it declares no interface with the framework.
- **The agile-leaf ledger**: this repository keeps none. No commit has changed the application
  outside a build. The version bump `35d1083` changed only `pyproject.toml`'s version, in this
  repository and in its build template.
- **The module-logger check** (`grep -c "logger\."`, parent against build): the application
  prescribes no logging, and the promoted code has none.
- **`FRAMEWORK_DISCIPLINE.md` and `FRAMEWORK_ARCHITECT.md`** references: read them as context only.
  This repository's Project Architect writes this brief and reads your report in its close packet.
- **Container paths and commands** (`/app`, `docker compose exec`, `modules/*/tests`,
  `modules/*/ptests_parent`): use the host-direct forms above, with `ptests_parent/` at the build
  root.
