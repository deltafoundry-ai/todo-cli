# todo

A small command-line to-do list. Tasks live in a SQLite file, accessed with
`asyncio` + `aiosqlite` and modelled with Pydantic.

## Install

Requires Python 3.11 or newer.

```sh
pip install -e .            # installs the `todo` command
pip install -e '.[dev]'     # also installs pytest and pytest-timeout
```

## Usage

```
todo [--db PATH] add TITLE [--due DATETIME]
todo [--db PATH] list [--overdue]
todo [--db PATH] done ID
todo [--db PATH] rm ID
```

`--db PATH` is a global option and goes **before** the command. It chooses the
SQLite file (created if it doesn't exist); the default is `todo.db` in the
current directory.

```console
$ todo add "Write report" --due 2030-01-31T17:00
Added task 1: Write report
$ todo add "Buy milk"
Added task 2: Buy milk
$ todo list
ID  S  DUE               TITLE
 1     2030-01-31 17:00  Write report
 2     -                 Buy milk
$ todo done 2
Completed task 2: Buy milk
$ todo --db work.db list --overdue
No tasks.
$ todo rm 1
Removed task 1
```

In `list`, the `S` column is `x` for done tasks and `!` for tasks that are
overdue. `list --overdue` shows only tasks that are not done and whose due time
has passed, most overdue first. Due times are displayed in local time.

### Due times

`--due` takes an ISO-8601 datetime, e.g. `2030-01-31`, `2030-01-31T17:00`,
`2030-01-31T17:00:00+02:00` or `2030-01-31T15:00:00Z`. A value without a UTC
offset is interpreted as **local time**. Times are stored in UTC.

### Exit status

`0` on success; `1` for runtime errors (an unknown task id, an empty or blank
title, an unusable database file) and when standard output is closed while
`todo` prints a command's result; `2` for invalid command-line arguments,
including a due time that is not ISO-8601 or is out of range.

## Tasks

| field        | description                                |
|--------------|--------------------------------------------|
| `id`         | integer, assigned by SQLite, never reused  |
| `title`      | string, not empty or only whitespace       |
| `done`       | boolean                                    |
| `created_at` | UTC datetime, set when the task is added   |
| `due_at`     | optional UTC datetime                      |

## Development

```sh
pip install -e '.[dev]'
pytest
```

Layout: `src/todo/models.py` (Pydantic `Task`), `storage.py` (async
`TaskStore`), `cli.py` (argument parsing and output).
