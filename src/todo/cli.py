from __future__ import annotations

import argparse
import asyncio
import sqlite3
import sys
from datetime import datetime
from typing import Sequence

from pydantic import ValidationError

from .models import Task, ensure_utc
from .storage import TaskStore

DEFAULT_DB = "todo.db"


class CliError(Exception):
    """A user-facing error: printed to stderr, exit status 1."""


def iso_datetime(text: str) -> datetime:
    try:
        return datetime.fromisoformat(text)
    except ValueError:
        raise argparse.ArgumentTypeError(
            f"invalid ISO-8601 datetime: {text!r} "
            "(example: 2030-01-31T17:00 or 2030-01-31T17:00:00+02:00)"
        ) from None


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="todo", description="A small to-do list.")
    parser.add_argument(
        "--db",
        default=DEFAULT_DB,
        metavar="PATH",
        help=f"SQLite database file (default: {DEFAULT_DB} in the current directory)",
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
        "--overdue", action="store_true", help="only tasks that are not done and past due"
    )

    p_done = sub.add_parser("done", help="mark a task as done")
    p_done.add_argument("id", type=int)

    p_rm = sub.add_parser("rm", help="remove a task")
    p_rm.add_argument("id", type=int)

    return parser


def _local(value: datetime) -> str:
    return ensure_utc(value).astimezone().strftime("%Y-%m-%d %H:%M")


def format_tasks(tasks: Sequence[Task]) -> str:
    if not tasks:
        return "No tasks."
    rows = [
        (
            str(t.id),
            "x" if t.done else ("!" if t.is_overdue() else " "),
            _local(t.due_at) if t.due_at else "-",
            t.title,
        )
        for t in tasks
    ]
    id_w = max(len("ID"), *(len(r[0]) for r in rows))
    due_w = max(len("DUE"), *(len(r[2]) for r in rows))
    lines = [f"{'ID':>{id_w}}  S  {'DUE':<{due_w}}  TITLE"]
    lines += [f"{i:>{id_w}}  {s}  {d:<{due_w}}  {title}" for i, s, d, title in rows]
    return "\n".join(lines)


async def run(args: argparse.Namespace) -> str:
    async with TaskStore(args.db) as store:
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
        if args.command == "rm":
            if not await store.remove(args.id):
                raise CliError(f"no task with id {args.id}")
            return f"Removed task {args.id}"
    raise AssertionError(f"unhandled command {args.command!r}")


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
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
