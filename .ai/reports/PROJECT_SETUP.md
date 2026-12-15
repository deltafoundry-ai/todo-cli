# Project setup — 2026-12-15

This repository was set up as a Directive Loop satellite with its own Project Architect. Its first
directive is captured in a later session. The application's code and tests were not changed: they
are still the commit tagged `v0-one-shot`.

## What was created

| Path | What it is |
|---|---|
| `CLAUDE.md` | Shared facts for every session: it assigns no role, has a table of the two roles, the execution rules (host-direct, `.venv/bin/pytest` from the root, the build fence) and where things are. |
| `blueprints/personas/PROJECT_ARCHITECT.md` | The Project Architect: role, ownership, the cycle, the directive, reviews, the gate, closing a build, releasing, ground rules. The project is named once, in §1. |
| `blueprints/personas/CLAUDE_CODING_AGENT.md` | The coding persona every build runs: the framework's `CLAUDE_CODING_AGENT.md` at framework commit `57b9c7c`, with only how the code and suite run and the paths changed (listed below). |
| `.ai/_directives/` | Empty; `.gitkeep` holds it in git until the first directive lands. |
| `.ai/reports/` | This report. |

The coding persona's changes from the framework's copy: host-direct environment in place of the
container (`src/`, `tests/`, `.venv/bin/python`, `.venv/bin/pytest`, no shell guard); networking
without containers; database isolation by `:memory:` or a `tmp_path` file, never the default
database in the build root; dropped as framework-only: the `C-NNN` interface catalogue, the
shipped-file parser rule, both lazy-import rules, Poetry and Dockerfile dependencies, the
mounted-artifact guard rule (its negation kept); framework examples removed from the single-writer
and sync-vs-async rules; dependencies declared in `dependencies` and the `dev` extra; the logger
detector "run outside your build". Everything else is word for word.

## What was checked

- **Every `deltactl` command** in `CLAUDE.md` and the architect, against `--help` and the console's
  README: `session architect --project/--build`, `next --build`, `plan`, `init --source`,
  `eval anchors --directive --build --directives-dir`, `gate run --build --directive`,
  `harvest --build --no-backlog`, `promote satellite --build --repo --dry-run`,
  `promote release --tag --dry-run`.
- **What the console does for a satellite build**, in its code: `session architect --project`
  appends this checkout's `blueprints/personas/PROJECT_ARCHITECT.md` and runs here; `next` names
  the Project Architect for the warnings record, the review brief, the gate span, the review's
  givens and the close packet, and reads the brief, gate reports, anchor records and reviews from
  this repository's `.ai/reports/`; neither review starts without `REVIEW_BRIEF_<build>.md`; the
  build is closed only by a commit here carrying `Close-Packet: <build>`; `gate run` finds a
  satellite build's scripts at `scripts/verify_<snake_case stem>.py` in the build.
- **What the framework does for a satellite build**, in its code: `init --source` copies this
  checkout's `scaffold/<template>/`, `blueprints/` and `scaffold/` into the build, installs the
  build fence and the event hook but not the shell guard, and records this checkout in
  `.ai/source_root`; the Foreman appends the build's own
  `blueprints/personas/CLAUDE_CODING_AGENT.md`, so this project's persona is the one its builds run.
- **The suite**, in a fresh `.venv/` (Python 3.15.2, the package installed editable with its
  `test` extra: pytest 9.2.0, aiosqlite 0.22.1, pydantic 2.14.4): `.venv/bin/pytest` from the
  root, 22 passed.

## What the project needs before its first build

| # | Need | Why | Who | When |
|---|---|---|---|---|
| 1 | The directive: front door, contract (with §7.2, the gate) and golden | Nothing to plan without it | Project Architect with the Operator | The next session |
| 2 | A build template, `scaffold/<name>/`: the build's `CLAUDE.md`, and the pytest configuration | `deltactl init --source` copies it into each build, and refuses a checkout with no template under `scaffold/` | Project Architect | Before the first `deltactl init` |
| 3 | A `dev` extra | For a host-direct build, init runs `pip install -e '.[dev]'`; this package declares only `test`, so a build's `.venv/` would have no pytest. Either the package declares `dev` (through the directive) or the console is asked to read another extra | The Operator decides; the Project Architect amends or writes the request | Before the first `deltactl init` |
| 4 | `pytest-timeout` in that extra, and `--timeout=20` in the template's pytest configuration | The coding persona's timeout rules (subprocess timeouts below pytest's) assume it | Project Architect, in the template and the directive | With #2 and #3 |
| 5 | The CLI signature | The coding persona requires `parse_arguments(argv)` and `main(argv)`; the code has `build_parser()` and `main(argv)`. A build follows the persona unless the directive says otherwise | The Operator decides, during capture | The next session |
| 6 | `hard-assets.toml`, with its `[satellite]` table | `promote satellite` and `promote release` classify every tracked path by it, and refuse a path no rule matches | Project Architect drafts; the Operator decides what is published | Before the first promotion |
| 7 | A request to the console's architect | `deltactl session coding --build <build>` appends the framework's coding persona even for a satellite build, so a hand-run coding session here gets the wrong one. The Foreman is unaffected | Project Architect, as a request file in the console's `.ai/reports/` | When the Operator agrees; not needed for a Foreman-run build |

## What a long-lived project may add later

The Framework Architect's list of duties for every project architect asks for more than this
project starts with. Each can be added when it earns its place:

- **An agile-leaf ledger** (`.ai/AGILE_LEAF_LEDGER.md`): one row per commit made outside a build,
  discharged only when a build reproduces it.
- **The six-label declaration dispositions** (amended; declined as interior, stated or moot;
  deferred as a leaf or a decision), with the close packet's amended, interior and
  interior-reversal counts. This project starts with amended / declined / deferred.
- **Directive audits** before a rebuild whose directives may have lost their shape.
- **A request inbox**: requests from other repositories, read at each close packet.
- **A parent-only test** that guards what no build writes (the personas, `hard-assets.toml`).
- **A memory seed** for the architect, copied from the Framework Architect's memory.
