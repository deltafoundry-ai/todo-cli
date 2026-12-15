# Project Instructions — todo

This file is read by **every** Claude Code session started in this directory. It gives shared
facts only and assigns **no role**. The repository is `todo`, a command-line to-do list in Python
(asyncio, aiosqlite, Pydantic), kept as a Directive Loop satellite: a project with its own
directives, built from them by the framework (`deltactl init <build> --source <checkout>`). A
build is made in the framework's checkout, never here. A finished build is promoted back into this
repository as one commit.

## Roles are given explicitly, never by this file

Each Claude-run role receives its persona as an appended system prompt from
`blueprints/personas/`. The operator starts a role with the console command in the table, or,
without the console, by running `claude` from the directory named below with the persona appended:
`claude --append-system-prompt "$(cat blueprints/personas/<PERSONA>.md)"`.

> `deltactl` is the operator console: a separate tool, not part of this repository. Where it is
> installed, its commands work as written.

| role | persona | console command | where it runs |
|---|---|---|---|
| Project Architect | `PROJECT_ARCHITECT.md` | `deltactl session architect --project <checkout>`; `--build <build>` for a build's next step | This repository's root |
| Coding Agent (milestone Phase 1 / Phase 2) | `CLAUDE_CODING_AGENT.md` | none: the Foreman starts it in a build | In the build: the Foreman runs `claude -p … --append-system-prompt "<text of the build's blueprints/personas/CLAUDE_CODING_AGENT.md>"` for every phase. `init --source` copies `blueprints/` from this repository into the build |

`deltactl next --build <build>` names a build's next step, whose it is, and the command that starts it.

**If no persona was given, you have no role.** Act as a general assistant in this repository.
Do not take on a role's duties, such as amending the directive, writing a retrospective or
reviewing a build, unless the operator asks.

## Execution rules for every session

- **Host-direct.** There is no container. The package is installed editable in `.venv/` with its
  `dev` extra (pytest, pytest-timeout). Run Python as `.venv/bin/python` and the suite as
  `.venv/bin/pytest`, never the system `python` or `python3`, which lacks the package's
  dependencies.
- **Run them from the directory that holds this file.** A build has the same layout and its own
  `.venv/`. A command run from the wrong root returns plausible green output for the wrong tree.
- **Give every command that reads standard input its input:** a file, a pipe, a heredoc, or
  `< /dev/null`. A command left waiting on standard input hangs until the tool times out.
- **Always set explicit timeouts** on anything that can wait: a subprocess, a network call.
- **The build fence.** In a build, `.claude/fence.py` blocks a coding agent's tool call that
  reaches outside its build, this repository included. It is on only in the coding sessions the
  Foreman starts, which it marks with `DELTA_FOREMAN_SESSION=1`.

## Where things are

- `src/todo/`: the application. `tests/`: its suite. Both are what the last promoted build wrote;
  until the first promotion, they are the starting code, tagged `v0-one-shot`.
- `pyproject.toml`: the package, its `todo` entry point, its dependencies and its `dev` extra.
- `.ai/_directives/`: the project's directives. Each is a front-door `.md` plus `.contract.md`
  (prescription) and `.golden.md` (milestone structure). An `.architect.md`, when one exists,
  holds a directive's history; no code reads it.
- `.ai/reports/`: the architect's review briefs, gate reports and close-packet records, and the
  reviewer's reports.
- `blueprints/personas/`: this project's personas, replicated into every build.
