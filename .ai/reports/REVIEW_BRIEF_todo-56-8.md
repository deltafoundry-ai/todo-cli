# Review brief — todo-56-8

For the Adversarial Reviewer, both modes. Where this brief is silent, your persona holds.

## Why this build exists

`todo-56-8` implements **SD-01 Todo CLI** as amended at the todo-56-7 close packet (`a3572ae`) and
after the release of v0.1.2 (`225cb3e`), and after this build's pre-review (`79d5b8f`). It is the fourth build of `todo` to run, and its release is
to be **v0.1.3**. It has 2 milestones:

| milestone | covers | writes | §7.1 tests |
|---|---|---|---|
| M1 — Package, Model and Storage | contract §4.1, §4.2, §4.3 | `pyproject.toml` (kept as the tree holds it), `src/todo/__init__.py`, `models.py`, `storage.py`; `tests/test_models.py`, `tests/test_storage.py` | #1–#16 |
| M2 — Command-Line Interface | contract §4.4, §4.5 | `src/todo/cli.py`, `__main__.py`; `tests/test_cli.py` | #17–#34 |

**The plan's commits:**
- the plan commit `6065ccd`, made from this repository's `d5f22cf`, whose directive is the one
  `225cb3e` left (`d5f22cf` changed only the version);
- the `plan:` hand-edit `a1cbd89`, made after the pre-review. It carries `79d5b8f` (see "After the
  pre-review" below).

So the plan source is `79d5b8f`.

## What changed since the last promoted build

The last promoted build is **`todo-56-7`**: promotion commit `fb31ac8`, released and published as
**v0.1.2** (`b274a6e`). This repository's `src/` and `tests/` are that build's. Since then, only the
version (`d5f22cf`) has changed outside the directive.

**The directive.** SD-01 was amended twice before the plan, and once after the pre-review (below).
`.architect.md` holds the reasons:
- at `a3572ae`, from todo-56-7's build review (AR4-1 and O3);
- at `225cb3e`, from a finding outside the method. On Linux with Python 3.11 to 3.13,
  `strftime("%Y")` does not zero-pad a year below 1000. v0.1.2 stored such a due time in a form
  `fromisoformat` cannot read: `add` committed the row and then failed, and every later `list`
  failed. v0.1.2's suite fails #26 there. This host (macOS, Python 3.15) pads, so no earlier build
  or review could see it. The todo-56-6 close had declined the observation, and that decline was
  reversed.

§7.1 keeps 34 tests and §7.2 keeps 8 steps. The contract carries 12 `@produces` tags.

**Deliberate departures from the promoted code**, each decided by the Operator:

| # | departure from `todo-56-7` | contract |
|---|---|---|
| C1 | `--due` refuses a value whose UTC instant is before `1000-01-02T00:00:00Z` (was `0001-01-02T00:00:00Z`): exit 2, `due time out of range: '…'`. Every accepted due time then has a four-digit year in UTC and in any local zone, so `%Y` formats it alike on every platform | §4.4, §6, #26, #33 |
| C2 | `pyproject.toml`'s `version` is `0.1.3` (`d5f22cf`), set in the tree before the build | §4.1, gate step 8 |

**Tightened tests and gate, no change in behaviour** (`a3572ae`):
- #20 requires the database error to be one line ending in `\n` (AR4-1). Gate step 4's
  `--db nope/x.db list` row is the same predicate. §6 no longer cites #33 for the one-line rule:
  argparse refuses an out-of-range due time in two lines.
- #26 also accepts `9999-12-30T23:59:59.999999Z` (O3), so the upper bound is held to the
  microsecond.

The architect prototyped both amendments on scratch copies:
- **`a3572ae`:** the amended #20 passes on todo-56-7 and fails on your W-10 mutant (a second
  standard-error line). The new #26 value passes on todo-56-7 and fails with an upper bound one
  microsecond early (your P2-01).
- **`225cb3e`:** the moved bound passes its new cases on the host and in `python:3.11-slim` and
  `python:3.12-slim`. v0.1.2's code fails three of them on the host.

**Mode 2 proves them on the build:** they are part 1 of your mutation set.

**The README** says `2` covers a due time "out of range", which C1 widens without contradicting.
It states no range. Report any README claim the build contradicts.

## The plan's warnings

`PLAN_WARNINGS_todo-56-8.md` records the five detectors' replay: one warning, W-1. M1's line
introducing its acceptance criteria cites §7.1 #1–#16, which its carried text does not hold. The
criteria follow in the same file, so it was accepted without a hand edit. Four acceptance criteria
are restated rather than verbatim (#20, #22, #23, #26), and the record lists each. **Mode 1:** say
whether any restatement narrows what §7.1 asserts.

## After the pre-review

`AR_MODE1_PREREVIEW_todo-56-8.md` found SD01-23 (LOW) and one observation. The Operator had both
acted on before the build, with no behaviour change:

| item | amendment (`79d5b8f`) and plan edit (`a1cbd89`) |
|---|---|
| SD01-23 C1's lower bound pinned only to the second | #33 and the golden refuse `1000-01-01T23:59:59.999999Z`. M2's AC17 and its carried text carry it |
| observation: §6's "on any platform" | §6 says "on Linux and macOS". No milestone's text held the old wording |

The new value was prototyped on a scratch copy: the bound as stated refuses it, and a bound half a
second early accepts it and fails only that case. **Mode 2 proves it on the build:** the
pre-review's part-2 mutant (`<= 1000-01-01T23:59:59Z`, or a bound at `…23:59:59.5Z`) joins part 1.

## Watch items

Item 1 was taken up by the pre-review; SD01-23 above is its amendment. It stays listed so that
Mode 2 confirms it on the build.

Your persona's mutation set includes the guard of every amendment since todo-56-7 (part 1). Beyond
that:

1. **C1's bound.** Read how `iso_datetime` compares: against `1000-01-02T00:00:00+00:00`, after
   `ensure_utc`. Check that a naive value is read as local time (#33's `1000-01-02T01:00`). Check
   that the lowest accepted value, shown in the far western zones (`Etc/GMT+12`), still has a
   four-digit year.
2. **Platform independence (the reason for C1).** On this host every `%Y` pads, so a mutant with
   the old bound passes everything except #26 and #33's new values. If Docker and PyPI are at hand,
   run the build's suite once in `python:3.11-slim` (the floor of `requires-python`). The images
   are already pulled locally; the dependencies come from PyPI. This is a probe, not a gate step:
   the Operator declined a Linux gate step for now. The architect's Linux runs showed an
   "Event loop is closed" warning on 3.11 and 3.12, not examined. Say what it is if you see it.
3. **#20's one line.** Check that the build's #20 asserts the line count, or equality with one
   line, and kills W-10. Check gate step 4's row after the build.
4. **The restated criteria.** #22's fenced table in M2 is indented inside the list item. Check that
   the build's #22 compares against the table without that indentation.
5. **The version.** Check that the build's `pyproject.toml` holds `0.1.3` and is byte-identical to
   its copy in the build's first commit.

## The oracle

**The oracle is the promoted code, `todo-56-7`**: this repository's `src/` and `tests/`, or the tag
`v0.1.2`.
- Where the contract states a value, the contract governs.
- Where the contract is silent, compare with `todo-56-7`, graded by kind.
- Where they disagree, the departure is C1, C2 or a finding against the directive.
- **The oracle's suite** is this repository's `tests/` (40 test functions in three files, 51 cases).
  Copy it beside the build's suite as `ptests_parent/`, and triage each failure against C1 and C2
  before you count it. **One failure is expected:** the oracle's #26
  (`test_26_due_accepts_boundaries`) accepts `0001-01-02T00:00:00Z`, which C1 refuses. Its #33
  values (`0001-01-01T00:30`, `0001-01-01T23:59:59Z` and the naive `0001-01-02T01:00`) are refused
  by both builds.
- **Part 3 (a)** draws from those oracle tests whose names the build does not define.
- **Part 3 (b)** is `next_review_pool_b` in `AR_MODE2_POOL_todo-56-7.json`, 34 entries. Mutate the
  property each guarded, and judge it with this review's oracle.

## The environment: host-direct

- There is no container, no Docker and no Poetry in the method. Each tree has its own `.venv/`,
  the package installed editable with its `dev` extra. (Watch item 2's probe is the one exception,
  and optional.)
- Run everything from the **build root**, `<framework>/data/todo-56-8`: `.venv/bin/pytest`,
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
| the plan | `<framework>/data/todo-56-8/.ai/milestones/MILESTONE_1.md`, `MILESTONE_2.md`, `MILESTONE_PLAN_SD_01_Todo_CLI.md`; synthesis prompts in `.ai/synthesis/`; the hand-edit `a1cbd89` |
| the plan-warnings record | `<checkout>/.ai/reports/PLAN_WARNINGS_todo-56-8.md` |
| the last build's reviews and close | `<checkout>/.ai/reports/AR_MODE1_PREREVIEW_todo-56-7.md`, `AR_MODE2_BUILDREVIEW_todo-56-7.md`, `AR_MODE2_POOL_todo-56-7.json`, `CLOSE_PACKET_todo-56-7.md` |
| the gate (Mode 2) | contract §7.2, 8 steps (step 4's database row as amended at `a3572ae`); the script `scripts/verify_sd_01_todo_cli.py` in the build and the report `<checkout>/.ai/reports/GATE_SD_01_Todo_CLI_todo-56-8.md`, both written after the build |
| the anchor record (Mode 2) | `deltactl eval anchors --directive SD_01_Todo_CLI --build todo-56-8 --directives-dir .ai/_directives`; 12 `@produces` tags |
| your reports | `<checkout>/.ai/reports/AR_MODE1_PREREVIEW_todo-56-8.md`, `AR_MODE2_BUILDREVIEW_todo-56-8.md`, `AR_MODE2_POOL_todo-56-8.json` |

## What does not apply here

- **The interface catalogue** (`INTERFACE_CONTRACTS.md`, `C-NNN`) and **cross-directive interface
  checks**: there is one directive, and it declares no interface with the framework.
- **The agile-leaf ledger**: this repository keeps none. No commit has changed the application
  outside a build. The version bump `d5f22cf` changed only `pyproject.toml`'s version, in this
  repository and in its build template.
- **The module-logger check** (`grep -c "logger\."`, parent against build): the application
  prescribes no logging, and the promoted code has none.
- **`FRAMEWORK_DISCIPLINE.md` and `FRAMEWORK_ARCHITECT.md`** references: read them as context only.
  This repository's Project Architect writes this brief and reads your report in its close packet.
- **Container paths and commands** (`/app`, `docker compose exec`, `modules/*/tests`,
  `modules/*/ptests_parent`): use the host-direct forms above, with `ptests_parent/` at the build
  root.
