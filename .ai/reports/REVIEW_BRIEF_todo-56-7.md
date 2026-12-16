# Review brief — todo-56-7

For the Adversarial Reviewer, both modes. Where this brief is silent, your persona holds.

## Why this build exists

`todo-56-7` implements **SD-01 Todo CLI** as amended at the todo-56-6 close packet (`7433311`), and
after this build's pre-review at `239d476`. It is the third build of `todo` to run, and its release is to be **v0.1.2**. It has 2 milestones:

| milestone | covers | writes | §7.1 tests |
|---|---|---|---|
| M1 — Package, Model and Storage | contract §4.1, §4.2, §4.3 | `pyproject.toml` (kept as the tree holds it), `src/todo/__init__.py`, `models.py`, `storage.py`; `tests/test_models.py`, `tests/test_storage.py` | #1–#16 |
| M2 — Command-Line Interface | contract §4.4, §4.5 | `src/todo/cli.py`, `__main__.py`; `tests/test_cli.py` | #17–#34 |

**The plan's commits:**
- the plan commit `84d3983`, made from this repository's `fc0536c`, whose directive is the one
  `7433311` left (`fc0536c` changed only the version);
- the `plan:` hand-edit `e208603`, made after the pre-review. It carries `239d476` (see "After the
  pre-review" below).

So the plan source is `239d476`.

## What changed since the last promoted build

The last promoted build is **`todo-56-6`**: promotion commit `aec903f`, released and published as
**v0.1.1** (`f40bffa`). This repository's `src/` and `tests/` are that build's. Since then, only
the README (`0ec5150`) and the version (`fc0536c`) have changed.

**The directive.** SD-01 was amended at `7433311`, from todo-56-6's build review (AR3-1 to AR3-5
and one observation), and at `239d476`, from this build's pre-review. `.architect.md` holds the reasons and the finding-to-amendment map.
§7.1 keeps 34 tests and §7.2 keeps 8 steps. The contract carries 12 `@produces` tags.

**Deliberate departures from the promoted code**, each decided by the Operator:

| # | departure from `todo-56-6` | contract |
|---|---|---|
| B1 | `--due` refuses a value whose UTC instant is before `0001-01-02T00:00:00Z` or not before `9999-12-31T00:00:00Z`: exit 2, `due time out of range: '…'`. These were accepted before, and an accepted `9999-12-31T23:00:00Z` broke every later `list` east of UTC with an `OverflowError` traceback (AR3-1) | §4.4, §6, #26, #33 |
| B2 | `pyproject.toml`'s `version` is `0.1.2` (`fc0536c`), set in the tree before the build | §4.1, gate step 8 |

**Tightened tests and gate, no change in behaviour** (`7433311`):
- #22 runs through `main` in the zone `UTC`: two `add`s, then `list` prints §4.4's table (AR3-2).
  The golden now quotes §7.1's "each through `main([...])`" preamble, which todo-56-6's M2 dropped.
- #1 constructs a `Task` directly at `+02:00`; #2 checks an explicit `now` strictly (AR3-3).
- `iso_datetime` returns `fromisoformat`'s value unconverted, stated in §4.4 and tested directly
  in #26 (AR3-4).
- Gate step 8 reads `pyproject.toml` and `__init__.py` as bytes (AR3-5).
- §4.4's exit line scopes the quiet `1` to standard output closed "while `main` prints".

The architect prototyped the new cases on a scratch copy of todo-56-6 with B1 made. All passed, and
each failed on its drift: todo-56-6 as built, each bound alone, `list` sorted by title, a converted
return, `<=` in `is_overdue`, and the validator on `created_at` only. **Mode 2 proves them on the
build:** they are part 1 of your mutation set.

**The README** already says that `2` covers a due time "out of range", which B1 widens without
contradicting. Report any README claim the build contradicts.

## The plan's warnings

`PLAN_WARNINGS_todo-56-7.md` records the five detectors' replay: one warning, W-1. M2's "CLI Test
Suite" specification says "Implements tests #17 through #34 from Contract §7.1", which its carried
text does not hold. The same file's Acceptance Criteria 1–18 are those tests, verbatim. It was
accepted without a hand edit. **Mode 1:** say whether the local numbering costs anything.

## After the pre-review

`AR_MODE1_PREREVIEW_todo-56-7.md` found SD01-21 and SD01-22 (both LOW). The Operator had both
amended before the build, with no behaviour change:

| finding | amendment (`239d476`) and plan edit (`e208603`) |
|---|---|
| SD01-21 no naive value reaches B1's margin | #33 adds the naive `0001-01-02T01:00` (UTC `0001-01-01T23:00:00Z` in the fixed zone), refused; §4.4 says the instant is the one `ensure_utc` gives. M2's AC17 and its `iso_datetime` rule carry it |
| SD01-22 M2 lost §4.4's example table | the golden quotes the three lines where #22 asserts them, so M2's carried text holds them |

The new case was prototyped beside §4.4 as stated. §4.4 refuses it, and the naive-as-UTC drift
accepts it. **Mode 2 proves both on the build:** the naive-as-UTC mutant and the `DUE`-width
mutant (`due_width = len("DUE")`) join part 1, and the pre-review's prediction table names the
rest. Check that the build's #22 compares with the quoted literal, not with a string that
`format_tasks` renders.

## Watch items

Items 1 and 4 were taken up by the pre-review and are now amended (above). They stay listed so
that Mode 2 confirms them on the build. Item 3 was cleared as an Operator-decided scope.

Your persona's mutation set includes the guard of every amendment since todo-56-6 (part 1). Beyond
that:

1. **B1's four boundary instants.** #26 accepts `9999-12-30T23:59:59Z` and `0001-01-02T00:00:00Z`,
   and #33 refuses `9999-12-31T00:00:00Z` and `0001-01-01T23:59:59Z`. Read how `iso_datetime`
   compares: against what bounds, in which zone, and after which conversion. A naive value is
   local time, so in `Etc/GMT-2` its UTC instant is two hours earlier. Say whether a naive value
   at either end is refused or accepted as §4.4 says.
2. **The order of B1's checks.** §4.4 refuses both what `ensure_utc` cannot convert and what lies
   inside the margin, with one message. Check that the `OverflowError` and `ValueError` arms still
   exist, so `9999-12-31T23:30:00-01:00` is refused and not a traceback. Check also that the
   margin check does not shadow the "invalid ISO-8601" message.
3. **Rows already stored.** B1 refuses at parse time only. A database that v0.1.0 or v0.1.1 wrote
   can hold a due time inside the margin, and §4.4 prescribes nothing for reading one. Say whether
   such a row still breaks `list` east of UTC on this build, and whether that is the directive's gap
   or out of scope. Grade it by kind.
4. **#22 through `main`.** Check that the build's #22 calls `main` for both `add`s and the `list`,
   under §5.3's fixture with `UTC`, and compares the whole printed output with §4.4's table.
5. **W-1's numbering.** M2's tests may be named for §7.1's numbers or for M2's local ones. Count
   §7.1's 34 properties in the suite by property, not by name.
6. **The version.** Check that the build's `pyproject.toml` holds `0.1.2` and is byte-identical to
   its copy in the build's first commit.

## The oracle

**The oracle is the promoted code, `todo-56-6`**: this repository's `src/` and `tests/`, or the tag
`v0.1.1`.
- Where the contract states a value, the contract governs.
- Where the contract is silent, compare with `todo-56-6`, graded by kind.
- Where they disagree, the departure is B1, B2 or a finding against the directive.
- **The oracle's suite** is this repository's `tests/` (41 test functions in three files). Copy it
  beside the build's suite as `ptests_parent/`. Triage each failure against B1 and B2 before you
  count it. No oracle test is expected to fail on B1: its only due times near the ends,
  `0001-01-01T00:30` and `9999-12-31T23:30:00-01:00` in `test_cli.py`, are refused by both builds.
- **Part 3 (a)** draws from those oracle tests whose names the build does not define.
- **Part 3 (b)** is `next_review_pool_b` in `AR_MODE2_POOL_todo-56-6.json`, 21 entries. Mutate the
  property each guarded, and judge it with this review's oracle.

## The environment: host-direct

- There is no container, no Docker and no Poetry. Each tree has its own `.venv/`, the package
  installed editable with its `dev` extra.
- Run everything from the **build root**, `<framework>/data/todo-56-7`: `.venv/bin/pytest`,
  `.venv/bin/python`, `.venv/bin/todo`. Never the system `python`. Never run from this
  repository's root: it has its own `.venv/` and `src/`, and returns green output for the wrong tree.
- Give every command its standard input (`< /dev/null`) and a timeout. #34 and any mutant of
  `main`'s printing need a real pipe, not `/dev/null`, on standard output.
- Due times show in local time. Run anything that compares them under a fixed `TZ`: `UTC` for
  §4.4's example, #22 and the gate's walkthrough, `Etc/GMT-2` for §5.3's fixed zone. The host's
  zone is CST (`-0600`). Record it beside any mutant of `ensure_utc`, `iso_datetime`'s bounds or the
  default `now`.
- **Mutation** (Mode 2) works on `src/todo/` in the build root. Run a mutant's suites one after
  the other. Run with `PYTHONDONTWRITEBYTECODE=1`, or clear `__pycache__` between mutants. Two
  rewrites of a module within one second can otherwise run the previous mutant's bytecode.
- This repository's root holds a `todo.db` the Operator made by hand. It is not a build artifact;
  leave it alone.

## Where things are

| what | where |
|---|---|
| the directive | `<checkout>/.ai/_directives/SD_01_Todo_CLI.md` (front door), `.contract.md`, `.golden.md`; its history and the finding-to-amendment map in `.architect.md` |
| the plan | `<framework>/data/todo-56-7/.ai/milestones/MILESTONE_1.md`, `MILESTONE_2.md`, `MILESTONE_PLAN_SD_01_Todo_CLI.md`; synthesis prompts in `.ai/synthesis/`; the hand-edit `e208603` |
| the plan-warnings record | `<checkout>/.ai/reports/PLAN_WARNINGS_todo-56-7.md` |
| the last build's reviews and close | `<checkout>/.ai/reports/AR_MODE1_PREREVIEW_todo-56-6.md`, `AR_MODE2_BUILDREVIEW_todo-56-6.md`, `AR_MODE2_POOL_todo-56-6.json`, `CLOSE_PACKET_todo-56-6.md` |
| the gate (Mode 2) | contract §7.2, 8 steps (step 8 as amended at `7433311`; `239d476` left §7.2 as it was); the script `scripts/verify_sd_01_todo_cli.py` in the build and the report `<checkout>/.ai/reports/GATE_SD_01_Todo_CLI_todo-56-7.md`, both written after the build |
| the anchor record (Mode 2) | `deltactl eval anchors --directive SD_01_Todo_CLI --build todo-56-7 --directives-dir .ai/_directives`; 12 `@produces` tags |
| your reports | `<checkout>/.ai/reports/AR_MODE1_PREREVIEW_todo-56-7.md`, `AR_MODE2_BUILDREVIEW_todo-56-7.md`, `AR_MODE2_POOL_todo-56-7.json` |

## What does not apply here

- **The interface catalogue** (`INTERFACE_CONTRACTS.md`, `C-NNN`) and **cross-directive interface
  checks**: there is one directive, and it declares no interface with the framework.
- **The agile-leaf ledger**: this repository keeps none. No commit has changed the application
  outside a build. The version bump `fc0536c` changed only `pyproject.toml`'s version, in this
  repository and in its build template.
- **The module-logger check** (`grep -c "logger\."`, parent against build): the application
  prescribes no logging, and the promoted code has none.
- **`FRAMEWORK_DISCIPLINE.md` and `FRAMEWORK_ARCHITECT.md`** references: read them as context only.
  This repository's Project Architect writes this brief and reads your report in its close packet.
- **Container paths and commands** (`/app`, `docker compose exec`, `modules/*/tests`,
  `modules/*/ptests_parent`): use the host-direct forms above, with `ptests_parent/` at the build
  root.
