"""Command-line interface for todo."""

from __future__ import annotations

import argparse
import asyncio
import sqlite3
import sys
from collections.abc import Sequence
from datetime import datetime

from pydantic import ValidationError

from todo.models import Task
from todo.storage import TaskStore

DEFAULT_DB = "todo.db"


class CliError(Exception):
    """A user-facing runtime error."""


def iso_datetime(text: str) -> datetime:
    try:
        return datetime.fromisoformat(text)
    except ValueError:
        raise argparse.ArgumentTypeError(
            f"invalid ISO-8601 datetime: {text!r} "
            "(example: 2030-01-31T17:00 or 2030-01-31T17:00:00+02:00)"
        ) from None


def parse_arguments(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(prog="todo", description="A small to-do list.")
    parser.add_argument(
        "--db",
        default=DEFAULT_DB,
        metavar="PATH",
        help="SQLite database file (default: todo.db in the current directory)",
    )
    sub = parser.add_subparsers(dest="command", required=True, metavar="COMMAND")

    p_add = sub.add_parser("add", help="add a task")
    p_add.add_argument("title", help="task title")
    p_add.add_argument(
        "--due",
        type=iso_datetime,
        metavar="DATETIME",
        help="due time, ISO-8601 (times without a UTC offset are local time)",
    )

    p_list = sub.add_parser("list", help="list tasks")
    p_list.add_argument(
        "--overdue",
        action="store_true",
        help="only tasks that are not done and past due",
    )

    p_done = sub.add_parser("done", help="mark a task as done")
    p_done.add_argument("id", type=int)

    p_rm = sub.add_parser("rm", help="remove a task")
    p_rm.add_argument("id", type=int)

    return parser.parse_args(argv)


def format_tasks(tasks: Sequence[Task]) -> str:
    if not tasks:
        return "No tasks."
    rows = []
    for task in tasks:
        if task.done:
            status = "x"
        elif task.is_overdue():
            status = "!"
        else:
            status = " "
        due = task.due_at.astimezone().strftime("%Y-%m-%d %H:%M") if task.due_at else "-"
        rows.append((str(task.id), status, due, task.title))
    id_width = max(len("ID"), *(len(r[0]) for r in rows))
    due_width = max(len("DUE"), *(len(r[2]) for r in rows))
    lines = [("ID", "S", "DUE", "TITLE"), *rows]
    return "\n".join(
        f"{i:>{id_width}}  {s}  {d:<{due_width}}  {t}" for i, s, d, t in lines
    )


async def run(args: argparse.Namespace) -> str:
    store = TaskStore(args.db)
    async with store:
        if args.command == "add":
            try:
                task = await store.add(args.title, args.due)
            except ValidationError:
                raise CliError("title must not be empty") from None
            return f"Added task {task.id}: {task.title}"
        if args.command == "list":
            return format_tasks(await store.list(overdue=args.overdue))
        if args.command == "done":
            task = await store.mark_done(args.id)
            if task is None:
                raise CliError(f"no task with id {args.id}")
            return f"Completed task {task.id}: {task.title}"
        # rm
        if not await store.remove(args.id):
            raise CliError(f"no task with id {args.id}")
        return f"Removed task {args.id}"


def main(argv: list[str] | None = None) -> int:
    args = parse_arguments(argv)
    try:
        print(asyncio.run(run(args)))
    except CliError as exc:
        print(f"todo: error: {exc}", file=sys.stderr)
        return 1
    except (sqlite3.Error, OSError) as exc:
        print(f"todo: error: cannot use database {args.db!r}: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
