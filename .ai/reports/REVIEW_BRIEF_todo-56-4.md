# Review brief — todo-56-4

For the Adversarial Reviewer, both modes. Where this brief is silent, your persona holds.

## Why this build exists

`todo-56-4` is the first build of `todo`, a command-line to-do list in Python (asyncio, aiosqlite,
Pydantic), kept as a Directive Loop satellite. It is built from the project's one directive,
**SD-01 Todo CLI**, planned at this repository's commit `eeed449` into 2 milestones:

| milestone | covers | writes |
|---|---|---|
| M1 — Package, Model and Storage | contract §4.1, §4.2, §4.3 | `pyproject.toml`, `src/todo/__init__.py`, `models.py`, `storage.py`; `tests/test_models.py`, `tests/test_storage.py` |
| M2 — Command-Line Interface | contract §4.4, §4.5 | `src/todo/cli.py`, `__main__.py`; `tests/test_cli.py` |

It is the project's first build, so it gets both reviews.

## What changed since the last promoted build

No build has been promoted. The repository's `src/` and `tests/` are still the starting code, the
annotated tag `v0-one-shot` (commit `824ad03`): an app written in one shot, before any directive.

SD-01 is a **capture** of that code: it prescribes the code's observable behaviour, with six
deliberate departures, each decided by the Operator:

| # | departure from `v0-one-shot` | contract |
|---|---|---|
| D1 | `parse_arguments(argv) -> Namespace` replaces `build_parser()` | §4.4 |
| D2 | the `test` extra becomes `dev`, adding `pytest-timeout>=2`; pytest runs with `--timeout=20` | §4.1 |
| D3 | a title that is empty after stripping whitespace is rejected exactly as an empty title is (v0 accepted `"   "`) | §4.2, §4.4, §7.1 #3, #4, #16 |
| D4 | `__version__` reads the installed distribution's version, not a literal | §4.1 |
| D5 | the `Task` tests move to `tests/test_models.py` | §2 |
| D6 | the `python -m todo` test runs with `cwd=tmp_path` and `timeout=10` | §7.1 #24 |

## The oracle

Your persona says that before the first promotion the directive is the only oracle. This project
adds a second: **`v0-one-shot` is the oracle where the directive is silent**, and only there.
- Where the contract states a value, the contract governs, and a build that departs from it is a
  finding, whatever v0 does.
- Where the contract is silent, compare the build with v0, graded by kind as your persona says.
- Where v0 and the contract disagree, the departure is one of D1–D6 or a finding against the
  directive (a capture that missed or misstated v0). Read v0 with
  `git -C <checkout> show v0-one-shot:<path>`.
- **The oracle's suite** is v0's `tests/test_cli.py` and `tests/test_storage.py`. Copy them beside
  the build's suite as `ptests_oracle/` (no `ptests_parent`, no `modules/`). Expect failures that
  trace to D1–D6, and triage each one against that table before you count it.

## The environment: host-direct

- There is no container, no Docker and no Poetry. Each tree has its own `.venv/`, the package
  installed editable with its `dev` extra.
- Run everything from the **build root**, `<framework>/data/todo-56-4`: `.venv/bin/pytest`,
  `.venv/bin/python`, `.venv/bin/todo`. Never the system `python`, and never from this repository's
  root, which has its own `.venv/` and its own `src/` and returns green output for the wrong tree.
- Give every command its standard input (`< /dev/null`) and a timeout.
- The list table and the gate's README walkthrough show due times in local time: run anything
  that compares them with `TZ=UTC` in the environment.
- **Mutation** (Mode 2) works on `src/todo/` in the build root, the tree's canonical working
  directory; run a mutant's suites one after the other.

## Where things are

| what | where |
|---|---|
| the directive | `<checkout>/.ai/_directives/SD_01_Todo_CLI.md` (front door), `.contract.md`, `.golden.md`; its history and the reasons behind its rules in `.architect.md` |
| the plan | `<framework>/data/todo-56-4/.ai/milestones/MILESTONE_1.md`, `MILESTONE_2.md`, `MILESTONE_PLAN_SD_01_Todo_CLI.md`; synthesis prompts in `.ai/synthesis/` |
| the plan-warnings record | `<checkout>/.ai/reports/PLAN_WARNINGS_todo-56-4.md` |
| the gate (Mode 2) | contract §7.2; the script `scripts/verify_sd_01_todo_cli.py` in the build and the report `<checkout>/.ai/reports/GATE_SD_01_Todo_CLI_todo-56-4.md`, both written after the build |
| the anchor record (Mode 2) | `deltactl eval anchors --directive SD_01_Todo_CLI --build todo-56-4 --directives-dir .ai/_directives`; the contract carries 11 `@produces` tags |
| your reports | `<checkout>/.ai/reports/AR_MODE1_PREREVIEW_todo-56-4.md` and `AR_MODE2_BUILDREVIEW_todo-56-4.md` |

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
