# Review brief — todo-56-10

For the Adversarial Reviewer, both modes. Where this brief is silent, your persona holds.

## Why this build exists

`todo-56-10` implements **SD-01 Todo CLI** as amended at the todo-56-8 close packet (`6d90912`) and
after the todo-56-9 pre-review (`cbf4423`). It is the fifth build of `todo` to run, and its release
is to be **v0.1.4**. It has 2 milestones:

| milestone | covers | writes | §7.1 tests |
|---|---|---|---|
| M1 — Package, Model and Storage | contract §4.1, §4.2, §4.3 | `pyproject.toml` (kept as the tree holds it), `src/todo/__init__.py`, `models.py`, `storage.py`; `tests/test_models.py`, `tests/test_storage.py` | #1–#16 |
| M2 — Command-Line Interface | contract §4.4, §4.5 | `src/todo/cli.py`, `__main__.py`; `tests/test_cli.py` | #17–#34 |

**The plan's commits:**
- the plan commit `f540bf5`, made from this repository's `cbf4423`;
- the `plan:` hand-edit `cd45c74`, made after the pre-review. It carries `861448a` (see "After the
  pre-review" below).

So the plan source is `861448a`.

**`todo-56-9` was not built.** It was planned from `35d1083` and pre-reviewed
(`AR_MODE1_PREREVIEW_todo-56-9.md`). That review's three findings were amended at `cbf4423`. One of
them changes `pyproject.toml`, which a build keeps from its first commit, so the build was set
aside. Its plan, brief and pre-review stay on record. This build's close packet answers them.

## What changed since the last promoted build

The last promoted build is **`todo-56-8`**: promotion commit `a81f6eb`, released as **v0.1.3**
(`3611cc4`). This repository's `src/` and `tests/` are that build's. Since then, the version
(`35d1083`) and the dependency pin (`cbf4423`) changed outside the directive's text, in
`pyproject.toml` and the build template's copy.

**The directive.** SD-01 was amended twice. `.architect.md` holds the reasons:
- at `6d90912`, from todo-56-8's build review (AR5-1, AR5-2);
- at `cbf4423`, from todo-56-9's pre-review (SD01-24, SD01-25, SD01-26).

§7.1 keeps 34 tests. §7.2 keeps 8 steps; step 4 gains a row and step 8 a comparison. The contract
carries 12 `@produces` tags.

**Deliberate departures from the promoted code**, each decided by the Operator:

| # | departure from `todo-56-8` | contract |
|---|---|---|
| C1 | when opening the connection, executing the schema or committing raises any exception, `BaseException` included, `TaskStore.__aenter__` closes the connection, then re-raises only after that connection's `aiosqlite` worker thread has ended, joined off the event loop. On Linux, an unusable `--db` no longer adds a thread traceback ("Event loop is closed") after its one error line. v0.1.3 ships that traceback as a known issue | §4.3, #16 |
| C2 | `aiosqlite>=0.22` (was `>=0.19`): 0.19 to 0.21 have no `Connection._thread`, so C1 cannot run on them | §4.1, gate step 8 |
| C3 | `pyproject.toml`'s `version` is `0.1.4` (`35d1083`), set in the tree before the build | §4.1, gate step 8 |

**Tightened tests and gate, no change in behaviour:**
- #18 adds that `CliError` is a subclass of `Exception` (AR5-2).
- #16 adds a second clause, run unpatched: a store on a file holding exactly `not a database\n`
  raises `sqlite3.DatabaseError`, and no thread but the main thread is alive afterwards (SD01-24).
- Gate step 4 adds the row `--db notes.txt list` on such a file: exit `1` within `10` s, and one
  line of standard error (SD01-24).
- #16 adds a third clause after the pre-review: a slowed open, cancelled after `0.05` s, raises
  `asyncio.CancelledError` and leaves no thread but the main thread alive (SD01-27).
- Gate step 8 compares `src/todo/__main__.py` with §4.5's block, without its list indent (SD01-26).

**The cost the Operator accepted.** C1's rule and #16 name aiosqlite internals:
`Connection._thread`, `aiosqlite.core._connection_worker_thread` and the worker queue's `get`. C2
excludes the earlier versions that lack them. A later release that renames them fails #16.

**Prototypes.** The architect ran four `__aenter__` variants on scratch copies of todo-56-8:

| variant | #16, slowed failed open | #16, `not a database` file | `todo --db notes.txt list` |
|---|---|---|---|
| the promoted code: close on an init failure, no join | fails | passes (20 of 20) | exit 1, at once |
| join without a close, one handler (M1's literal reading in todo-56-9) | passes | fails (thread alive after the 5 s join) | never exits; killed at 15 s |
| join on a failed open only, no handler on init | passes | fails | never exits; killed at 15 s (the todo-56-9 pre-review predicted an exit) |
| close, then join, one handler (C1) | passes | passes (5 of 5) | exit 1, at once |

C1's variant also passes the promoted suite (56). With C1, 0 of 200 runs of
`todo --db nope/x.db list` in `python:3.12-slim` printed more than one line, against 17 of 200
without it.

**Mode 2 proves them on the build:** they are part 1 of your mutation set.

**The README** says `1` covers "an unusable database file", and names no aiosqlite version. The
exit status was `1` with the traceback too, so nothing here changes a README claim. Report any
README claim the build contradicts.

## The plan's warnings

`PLAN_WARNINGS_todo-56-10.md` records the five detectors' replay: **no warnings.** The plan file
is the golden, and both carried sections are what `_carry_appendices` produces.
- **Labels.** M2's acceptance criteria carry bold labels that name their §7.1 numbers.
- **Restated criteria.** Nine are restated rather than verbatim (#19, #22, #23, #24, #26, #30,
  #31, #32, #33). This brief first said eight, a miscount; your pre-review's table names all nine. The record lists each; most are punctuation. **Mode 1:** say whether any restatement
  narrows what §7.1 asserts.

## After the pre-review

`AR_MODE1_PREREVIEW_todo-56-10.md` found SD01-27 (LOW) and four observations. The Operator had
SD01-27 amended before the build, at `861448a`, carried by the hand edit `cd45c74`:

| item | answer |
|---|---|
| SD01-27 the handler's class unstated; `except Exception` survives | §4.3 and the golden say any exception, `BaseException` included; #16's third clause cancels a slowed open |
| O-1 blocking join; O-4 the queue wrapper | Mode 2 reads them |
| O-2 the join on the init path | declined: §4.3 keeps one rule for all three failures |
| O-3 M2's fixture line names only `Etc/GMT-2` | declined: #22 fails visibly if it is applied there |

The new clause was prototyped on scratch copies of todo-56-8, 5 runs each:

| `__aenter__` | #16 clause 3 (cancelled) |
|---|---|
| the promoted code | passes |
| close, then join, `except BaseException` (C1) | passes |
| the same with `except Exception` | **fails** (the worker is alive) |
| join without a close | fails |
| no handler on the init path | fails |

The `except Exception` form passes clauses 1 and 2. **Mode 2 proves it on the build:** it joins part
1 of your mutation set.

## Watch items

Your persona's mutation set includes the guard of every amendment since todo-56-8 (part 1). Beyond
that:

1. **C1's handler.** Read `__aenter__`.
   - Check that one path covers the open, the schema and the commit.
   - Check that it closes before it joins, catches `BaseException`, and lets the original error
     propagate.
   - Check that it joins off the loop with a finite timeout.
   - Mutants for part 1:
     - no join;
     - `join(0)`;
     - join without a close;
     - no close on an init failure;
     - no handler on the init path;
     - `except Exception` in place of `except BaseException`.

     Say which ones each #16 clause and gate step 4's new row kill.
   - A blocking join on the loop survives everything, by your todo-56-9 O-1. Read it and report it,
     if the build has one.
2. **#16's three clauses.** Check that they fail independently: a thread one clause leaves should
   not be the only reason another fails. Check that clause 3 cancels while the open or the schema
   is still waiting on the slowed worker, not after `__aenter__` has returned. Run #16 alone and in the full suite, several times. Check
   that the patch of `_connection_worker_thread` is undone.
3. **The non-database file.** Check that `todo --db notes.txt list` leaves `notes.txt` byte for
   byte as it was. The architect saw it unchanged on the promoted code.
4. **C2.** Check that the build's `pyproject.toml` asks `aiosqlite>=0.22`. Optional probe: in a
   scratch virtualenv holding aiosqlite 0.21.0, `pip install -e .` of the build should upgrade it.
5. **Linux (optional probe).** If Docker and PyPI are at hand, run the build's suite in
   `python:3.12-slim`. Then run 200 times each `todo --db nope/x.db list` and
   `todo --db notes.txt list`, and count the runs whose standard error holds more than one line.
   This is a probe, not a gate step.
6. **#18, `__main__.py` and the version.**
   - The build's #18 asserts `issubclass(CliError, Exception)`, or an equivalent.
   - `__main__.py` is byte-identical to §4.5's five lines.
   - `pyproject.toml` holds `0.1.4` and is byte-identical to its copy in the build's first commit.

## The oracle

**The oracle is the promoted code, `todo-56-8`**: this repository's `src/` and `tests/`, or the
tag `v0.1.3`.
- Where the contract states a value, the contract governs.
- Where the contract is silent, compare with `todo-56-8`, graded by kind.
- Where they disagree, the departure is C1, C2, C3 or a finding against the directive.
- **The oracle's suite** is this repository's `tests/` (37 test functions in three files, 56
  cases). Copy it beside the build's suite as `ptests_parent/`. Triage each failure against C1 to
  C3 before you count it. **No failure is expected:** no departure changes an outcome that the
  oracle's suite checks.
- **Part 3 (a)** draws from those oracle tests whose names the build does not define.
- **Part 3 (b)** is `next_review_pool_b` in `AR_MODE2_POOL_todo-56-8.json`, 38 entries. Mutate the
  property each guarded, and judge it with this review's oracle.

## The environment: host-direct

- There is no container, no Docker and no Poetry in the method. Each tree has its own `.venv/`,
  the package installed editable with its `dev` extra. Watch items 4 and 5 are the exceptions, and
  both are optional.
- Run everything from the **build root**, `<framework>/data/todo-56-10`: `.venv/bin/pytest`,
  `.venv/bin/python`, `.venv/bin/todo`. Never the system `python`. Never run from this
  repository's root: it has its own `.venv/` and `src/`, and returns green output for the wrong tree.
- Give every command its standard input (`< /dev/null`) and a timeout. #34 and any mutant of
  `main`'s printing need a real pipe, not `/dev/null`, on standard output.
- **A mutant may hang** (the join without a close does). Use a timeout on every suite run and
  every probe.
- **Time zones.** Due times show in local time, so run anything that compares them under a fixed
  `TZ`:
  - `UTC` for §4.4's example, #22 and the gate's walkthrough;
  - `Etc/GMT-2` for §5.3's fixed zone.

  The host's zone is CST (`-0600`). Record it beside any mutant of `ensure_utc`, `iso_datetime`'s
  bounds or the default `now`.
- **Mutation** (Mode 2) works on `src/todo/` in the build root. Run a mutant's suites one after
  the other. Run with `PYTHONDONTWRITEBYTECODE=1`, or clear `__pycache__` between mutants.
- This repository's root holds a `todo.db` the Operator made by hand. It is not a build artifact;
  leave it alone.

## Where things are

| what | where |
|---|---|
| the directive | `<checkout>/.ai/_directives/SD_01_Todo_CLI.md` (front door), `.contract.md`, `.golden.md`; its history in `.architect.md` |
| the plan | `<framework>/data/todo-56-10/.ai/milestones/MILESTONE_1.md`, `MILESTONE_2.md`, `MILESTONE_PLAN_SD_01_Todo_CLI.md`; synthesis prompts in `.ai/synthesis/` |
| the plan-warnings record | `<checkout>/.ai/reports/PLAN_WARNINGS_todo-56-10.md` |
| the set-aside build | `<framework>/data/todo-56-9`; `<checkout>/.ai/reports/PLAN_WARNINGS_todo-56-9.md`, `REVIEW_BRIEF_todo-56-9.md`, `AR_MODE1_PREREVIEW_todo-56-9.md` |
| the last build's reviews and close | `<checkout>/.ai/reports/AR_MODE1_PREREVIEW_todo-56-8.md`, `AR_MODE2_BUILDREVIEW_todo-56-8.md`, `AR_MODE2_POOL_todo-56-8.json`, `CLOSE_PACKET_todo-56-8.md` |
| the gate (Mode 2) | contract §7.2, 8 steps, as amended at `cbf4423`; the script `scripts/verify_sd_01_todo_cli.py` in the build and the report `<checkout>/.ai/reports/GATE_SD_01_Todo_CLI_todo-56-10.md`, both written after the build |
| the anchor record (Mode 2) | `deltactl eval anchors --directive SD_01_Todo_CLI --build todo-56-10 --directives-dir .ai/_directives`; 12 `@produces` tags |
| your reports | `<checkout>/.ai/reports/AR_MODE1_PREREVIEW_todo-56-10.md`, `AR_MODE2_BUILDREVIEW_todo-56-10.md`, `AR_MODE2_POOL_todo-56-10.json` |

## What does not apply here

- **The interface catalogue** (`INTERFACE_CONTRACTS.md`, `C-NNN`) and **cross-directive interface
  checks**: there is one directive, and it declares no interface with the framework.
- **The agile-leaf ledger**: this repository keeps none. No commit has changed the application
  outside a build. `35d1083` and `cbf4423` changed `pyproject.toml` (the version and the pin) in
  this repository and its build template, and the second also changed the directive.
- **The module-logger check** (`grep -c "logger\."`, parent against build): the application
  prescribes no logging, and the promoted code has none.
- **`FRAMEWORK_DISCIPLINE.md` and `FRAMEWORK_ARCHITECT.md`** references: read them as context only.
  This repository's Project Architect writes this brief and reads your report in its close packet.
- **Container paths and commands** (`/app`, `docker compose exec`, `modules/*/tests`,
  `modules/*/ptests_parent`): use the host-direct forms above, with `ptests_parent/` at the build
  root.
