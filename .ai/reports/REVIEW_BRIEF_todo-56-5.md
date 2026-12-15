# Review brief — todo-56-5

For the Adversarial Reviewer, both modes. Where this brief is silent, your persona holds.

## Why this build exists

`todo-56-5` is the first build of `todo` that will run: a command-line to-do list in Python
(asyncio, aiosqlite, Pydantic), kept as a Directive Loop satellite. It is built from the project's
one directive, **SD-01 Todo CLI**, as amended at `ca71577`, planned at this repository's commit
`3e3d1b6` into 2 milestones:

| milestone | covers | writes | §7.1 tests |
|---|---|---|---|
| M1 — Package, Model and Storage | contract §4.1, §4.2, §4.3 | `pyproject.toml`, `src/todo/__init__.py`, `models.py`, `storage.py`; `tests/test_models.py`, `tests/test_storage.py` | #1–#16 |
| M2 — Command-Line Interface | contract §4.4, §4.5 | `src/todo/cli.py`, `__main__.py`; `tests/test_cli.py` | #17–#31 |

It is the project's first build to run, so it gets both reviews.

## What changed

**Since the last promoted build:** none has been promoted. The repository's `src/` and `tests/`
are still the starting code, the annotated tag `v0-one-shot` (commit `824ad03`).

**Since the previous plan, `todo-56-4`:** that build was planned, pre-reviewed
(`AR_MODE1_PREREVIEW_todo-56-4.md`) and superseded unbuilt (`CLOSE_PACKET_todo-56-4.md`). Its
findings were amended into SD-01 at `ca71577`:
- §5.3 fixes the local time zone in tests at `Etc/GMT-2`;
- §4.3 clears the connection on exit;
- §6 is rescoped, and names its carriers;
- §7.1 grows from 24 to 31 tests;
- §7.2 gains step 7, which lists `src/todo/`.

The `.architect.md` maps each finding to its amendment. **Carry those findings forward as watch
items, as your persona says:** a pre-review finding closes when the contract is edited, and Mode 2
confirms that the edit holds in the build.

SD-01 is a **capture** of `v0-one-shot`, with six deliberate departures, each decided by the
Operator:

| # | departure from `v0-one-shot` | contract |
|---|---|---|
| D1 | `parse_arguments(argv) -> Namespace` replaces `build_parser()` | §4.4 |
| D2 | the `test` extra becomes `dev`, adding `pytest-timeout>=2`; pytest runs with `--timeout=20` | §4.1 |
| D3 | a title that is empty after stripping whitespace is rejected exactly as an empty title is (v0 accepted `"   "`) | §4.2, §4.4, §7.1 #3, #5, #19 |
| D4 | `__version__` reads the installed distribution's version, not a literal | §4.1 |
| D5 | the `Task` tests move to `tests/test_models.py` | §2 |
| D6 | the `python -m todo` test runs with `cwd=tmp_path` and `timeout=10` | §7.1 #29 |

The amendment's new tests pin behaviour v0 already had; they are not departures. Prototyped against
v0, all of them pass.

## The plan's warnings

`PLAN_WARNINGS_todo-56-5.md` records one detector warning: M1 cites Contract §2 for the module
list without holding it. It was accepted without a hand edit, so the plan is as `plan` wrote it.
It leaves one Mode 2 watch item: M1's tests hold no closed-set check of `src/todo/`.

## The oracle

Your persona says that before the first promotion the directive is the only oracle. This project
adds a second: **`v0-one-shot` is the oracle where the directive is silent**, and only there.
- Where the contract states a value, the contract governs, and a build that departs from it is a
  finding, whatever v0 does.
- Where the contract is silent, compare the build with v0, graded by kind as your persona says.
- Where v0 and the contract disagree, the departure is one of D1–D6 or a finding against the
  directive. Read v0 with `git -C <checkout> show v0-one-shot:<path>`.
- **The oracle's suite** is v0's `tests/test_cli.py` and `tests/test_storage.py`. Copy them beside
  the build's suite as `ptests_oracle/` (no `ptests_parent`, no `modules/`), and triage each failure
  against D1–D6 before you count it.

## The environment: host-direct

- There is no container, no Docker and no Poetry. Each tree has its own `.venv/`, the package
  installed editable with its `dev` extra.
- Run everything from the **build root**, `<framework>/data/todo-56-5`: `.venv/bin/pytest`,
  `.venv/bin/python`, `.venv/bin/todo`. Never the system `python`, and never from this repository's
  root, which has its own `.venv/` and its own `src/` and returns green output for the wrong tree.
  `<framework>/data/todo-56-4` is the superseded plan, not this build.
- Give every command its standard input (`< /dev/null`) and a timeout.
- Due times show in local time. Run anything that compares them under a fixed `TZ`: `UTC` for
  §4.4's example and the gate's walkthrough, `Etc/GMT-2` for §5.3's fixed zone.
- **Mutation** (Mode 2) works on `src/todo/` in the build root, the tree's canonical working
  directory. Run a mutant's suites one after the other. Record the host's zone beside any mutant
  of `ensure_utc`.

## Where things are

| what | where |
|---|---|
| the directive | `<checkout>/.ai/_directives/SD_01_Todo_CLI.md` (front door), `.contract.md`, `.golden.md`; its history, the reasons behind its rules and the finding-to-amendment map in `.architect.md` |
| the plan | `<framework>/data/todo-56-5/.ai/milestones/MILESTONE_1.md`, `MILESTONE_2.md`, `MILESTONE_PLAN_SD_01_Todo_CLI.md`; synthesis prompts in `.ai/synthesis/` |
| the plan-warnings record | `<checkout>/.ai/reports/PLAN_WARNINGS_todo-56-5.md` |
| the previous plan's review and close | `<checkout>/.ai/reports/AR_MODE1_PREREVIEW_todo-56-4.md`, `CLOSE_PACKET_todo-56-4.md` |
| the gate (Mode 2) | contract §7.2, 7 steps; the script `scripts/verify_sd_01_todo_cli.py` in the build and the report `<checkout>/.ai/reports/GATE_SD_01_Todo_CLI_todo-56-5.md`, both written after the build |
| the anchor record (Mode 2) | `deltactl eval anchors --directive SD_01_Todo_CLI --build todo-56-5 --directives-dir .ai/_directives`; the contract carries 11 `@produces` tags |
| your reports | `<checkout>/.ai/reports/AR_MODE1_PREREVIEW_todo-56-5.md` and `AR_MODE2_BUILDREVIEW_todo-56-5.md` |

## What does not apply here

- **The interface catalogue** (`INTERFACE_CONTRACTS.md`, `C-NNN`) and **cross-directive interface
  checks**: there is one directive, and it declares no interface with the framework.
- **The agile-leaf ledger**: this repository keeps none, and no commit has been made to the
  application outside a build.
- **The module-logger check** (`grep -c "logger\."`, parent against build): the application
  prescribes no logging, and v0 has none.
- **`FRAMEWORK_DISCIPLINE.md` and `FRAMEWORK_ARCHITECT.md`** references: read them as context only.
  This repository's Project Architect writes this brief and reads your report in the close packet.
- **Container paths and commands** (`/app`, `docker compose exec`, `modules/*/tests`): use the
  host-direct forms above.
