"""The ``todo`` command-line interface."""

from __future__ import annotations

import argparse
import asyncio
import os
import sqlite3
import sys
from collections.abc import Sequence
from datetime import datetime, timezone

from pydantic import ValidationError

from todo.models import Task, ensure_utc
from todo.storage import TaskStore

DEFAULT_DB = "todo.db"

_MIN_DUE = datetime(1, 1, 2, tzinfo=timezone.utc)
_MAX_DUE = datetime(9999, 12, 31, tzinfo=timezone.utc)
_INT64_MIN = -(2**63)
_INT64_MAX = 2**63 - 1


class CliError(Exception):
    """A user-facing runtime error."""


def iso_datetime(text: str) -> datetime:
    """Parse an ISO-8601 datetime, unconverted, rejecting values that cannot be stored."""
    try:
        value = datetime.fromisoformat(text)
    except ValueError:
        raise argparse.ArgumentTypeError(
            f"invalid ISO-8601 datetime: {text!r} "
            "(example: 2030-01-31T17:00 or 2030-01-31T17:00:00+02:00)"
        ) from None
    try:
        instant = ensure_utc(value)
    except (ValueError, OverflowError):
        raise argparse.ArgumentTypeError(f"due time out of range: {text!r}") from None
    if instant < _MIN_DUE or instant >= _MAX_DUE:
        raise argparse.ArgumentTypeError(f"due time out of range: {text!r}")
    return value


def parse_arguments(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(prog="todo", description="A small to-do list.")
    parser.add_argument(
        "--db",
        default=DEFAULT_DB,
        metavar="PATH",
        help="SQLite database file (default: todo.db in the current directory)",
    )
    sub = parser.add_subparsers(dest="command", required=True, metavar="COMMAND")

    add = sub.add_parser("add", help="add a task")
    add.add_argument("title", help="task title")
    add.add_argument(
        "--due",
        type=iso_datetime,
        metavar="DATETIME",
        help="due time, ISO-8601 (times without a UTC offset are local time)",
    )

    lst = sub.add_parser("list", help="list tasks")
    lst.add_argument(
        "--overdue",
        action="store_true",
        help="only tasks that are not done and past due",
    )

    done = sub.add_parser("done", help="mark a task as done")
    done.add_argument("id", type=int)

    rm = sub.add_parser("rm", help="remove a task")
    rm.add_argument("id", type=int)

    return parser.parse_args(argv)


def _status(task: Task) -> str:
    if task.done:
        return "x"
    if task.is_overdue():
        return "!"
    return " "


def format_tasks(tasks: Sequence[Task]) -> str:
    if not tasks:
        return "No tasks."
    rows = [
        (
            str(t.id),
            _status(t),
            t.due_at.astimezone().strftime("%Y-%m-%d %H:%M") if t.due_at is not None else "-",
            t.title,
        )
        for t in tasks
    ]
    id_w = max(len("ID"), *(len(r[0]) for r in rows))
    due_w = max(len("DUE"), *(len(r[2]) for r in rows))
    lines = [("ID", "S", "DUE", "TITLE"), *rows]
    return "\n".join(
        f"{i:>{id_w}}  {s}  {d:<{due_w}}  {title}" for i, s, d, title in lines
    )


def _no_task(task_id: int) -> CliError:
    return CliError(f"no task with id {task_id}")


async def run(args: argparse.Namespace) -> str:
    if args.command in ("done", "rm") and not _INT64_MIN <= args.id <= _INT64_MAX:
        raise _no_task(args.id)
    async with TaskStore(args.db) as store:
        if args.command == "add":
            try:
                task = await store.add(args.title, due_at=args.due)
            except ValidationError:
                raise CliError("title must not be empty") from None
            return f"Added task {task.id}: {task.title}"
        if args.command == "list":
            return format_tasks(await store.list(overdue=args.overdue))
        if args.command == "done":
            task = await store.mark_done(args.id)
            if task is None:
                raise _no_task(args.id)
            return f"Completed task {task.id}: {task.title}"
        if args.command == "rm":
            if not await store.remove(args.id):
                raise _no_task(args.id)
            return f"Removed task {args.id}"
    raise CliError(f"unknown command {args.command!r}")


def main(argv: list[str] | None = None) -> int:
    args = parse_arguments(argv)
    try:
        output = asyncio.run(run(args))
    except CliError as exc:
        print(f"todo: error: {exc}", file=sys.stderr)
        return 1
    except sqlite3.Error as exc:
        print(f"todo: error: cannot use database {args.db!r}: {exc}", file=sys.stderr)
        return 1
    try:
        print(output, flush=True)
    except BrokenPipeError:
        os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())
        return 1
    return 0
