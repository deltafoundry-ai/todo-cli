# Strategic Directive: Todo CLI (SD-01)

This file is the directive's front door. The planner loads it, and its filename stem locates the
files that hold the directive:

| File | Holds |
|---|---|
| `SD_01_Todo_CLI.contract.md` | The prescription: the package, the task model, the storage layer, the command-line interface, the proscriptions and the acceptance criteria, including the gate (§7.2). The planner slices it by section for each milestone. |
| `SD_01_Todo_CLI.golden.md` | The milestone structure: the milestone list, the contract sections each milestone covers, and what each must carry. The planner injects it into every milestone prompt. |
| `SD_01_Todo_CLI.architect.md` | The directive's history. No code reads it. |

## Goal

Build **`todo`**, a command-line to-do list in Python: a `todo` command that adds, lists,
completes and removes tasks kept in a SQLite file, through `asyncio` and `aiosqlite`, with each
task modelled in Pydantic.

## Reading this directive

The contract and golden files are written for the agents that build from them: the planner reads
them, and the coding agent receives parts of them in each milestone. They hold prescriptions only.
The reasons behind them are in the `.architect.md` and in the commit messages.
