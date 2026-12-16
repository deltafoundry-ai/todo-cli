# Close packet — todo-56-8

**Build:** `todo-56-8`, planned from SD-01 Todo CLI at `d5f22cf`, then hand-edited to `79d5b8f`
(`a1cbd89`). Built in 2 milestones (`5274596`, `7a553ea`).
**Gate:** `GATE_SD_01_Todo_CLI_todo-56-8.md`, **PASS**, all 22 rows.
**Reviews:**
- `AR_MODE1_PREREVIEW_todo-56-8.md`: 1 LOW and one observation, amended before the build.
- `AR_MODE2_BUILDREVIEW_todo-56-8.md`: 1 MED, 1 LOW. The build reproduces the contract's text.

**Declarations:** `DECLARATIONS_todo-56-8.md`.
**Amendments:** SD-01 at `a3572ae` and `225cb3e` (before the plan), `79d5b8f` (before the build) and
`6d90912` (this close). Each was decided by the Operator, and the reasons are in `.architect.md` and
the commits.
**Closed:** 2026-12-16, by the Project Architect.

## Operator-review pauses

None. The Foreman's state records none, and neither retrospective requests one.

## A finding from outside the method

| finding | answer |
|---|---|
| The Framework Architect: on Linux with Python 3.11 to 3.13, a due time before year 1000 was stored unpadded and could not be read back; v0.1.2's suite failed #26 there. The todo-56-6 close had declined the `%Y` observation | **amended** `225cb3e`: the lower bound moved to `1000-01-02T00:00:00Z`. The build review confirmed it on the build and in `python:3.11-slim` |

## Declarations and retrospective lines

| item | answer |
|---|---|
| M1, M2 declarations | none declared; the build review followed both milestones' internal choices and found none a caller can see, apart from O1 |
| M1 future improvement: `pytest-asyncio` | **declined**: the tests use `asyncio.run`, which the `dev` extra supports (as at every close since todo-56-5) |
| M2 future improvement: fixed dates in the overdue test | **declined**: correct until 2999, and §7.1 #24 does not pin them; kind 3 |

## Plan warnings (`PLAN_WARNINGS_todo-56-8.md`)

| item | answer |
|---|---|
| W-1 M1 cites §7.1 #1–#16 in the line introducing its criteria | **declined** (a false positive in effect): the criteria follow in the same file, and the review found nothing mislabelled |

## Plan review (`AR_MODE1_PREREVIEW_todo-56-8.md`)

| finding | answer |
|---|---|
| SD01-23 (LOW) the year-1000 bound pinned only to the second | **amended** `79d5b8f` (#33 refuses `1000-01-01T23:59:59.999999Z`), carried by `a1cbd89`; the build review killed both of its mutants (P1-05, P1-06) |
| observation: §6's "on any platform" | **amended** `79d5b8f`: §6 says "on Linux and macOS" |

## Build review (`AR_MODE2_BUILDREVIEW_todo-56-8.md`)

| finding | answer |
|---|---|
| AR5-1 (MED) on Linux, an unusable database is sometimes followed by a thread traceback | **amended** `6d90912`: §4.3 has a failed open wait for aiosqlite's worker thread, and #16 forces the race on any host. For this release, **accepted by the Operator** as a known issue (below): every release since v0.1.0 has it |
| AR5-2 (LOW) `CliError`'s base class unguarded after promotion | **amended** `6d90912`: #18 adds that `CliError` is a subclass of `Exception` |
| AR5-2 (LOW) an extra module unguarded by the promoted suite | **declined**: gate step 7 holds it, as §6 assigns |
| O1 the id guard after the store opens (unlike v0.1.2) | **declined**, the third time: kind 3, as §4.4 says only that the store does not see the id |
| O2 `run`'s unreachable last line | **declined**: kind 3, contract silent |
| O3 the promoted suite gains guards | no action: AR4-1's and C1's guards, as intended |
| O4 P3b-09's oracle verdict | no action: explained by the deselected C1 test |

Nothing is deferred.

## Watch items

The build review closed SD01-23, AR4-1 and O3 by killed mutants, and confirmed C1 on the build and
on Linux. None is carried forward.

## For the release

Against the release blockers:
- **The gate passed.**
- **One finding says the code breaks the contract:** AR5-1 breaks §6's one-line rule on Linux.
  **The Operator accepted it for v0.1.3:** it is not new, its fix is amended at `6d90912`, and it
  ships with the next build.
- **Nothing is deferred.**
- **The README:** the build review read it against the build and found nothing contradicted. It
  states no due-time range; "out of range" covers C1.

So `todo-56-8` may be promoted and released as **v0.1.3** (`d5f22cf`).

**Release notes for the Operator**, to use when publishing:

> **Changed:** a due time before year 1000 is now refused (exit 2, `due time out of range`).
>
> **Known issues:**
> - On Linux, `todo` with an unusable `--db` path sometimes prints a thread traceback ("Event loop
>   is closed") after its error line. The exit status is still `1`. A fix is planned.
> - On Linux with Python 3.11 to 3.13, a due time before year 1000 that an earlier version stored
>   makes `todo list` fail. Find its id with
>   `sqlite3 todo.db "SELECT id, due_at FROM tasks WHERE instr(due_at, '-') < 5"`, then remove it
>   with `todo rm <id>`.
> - A due time that v0.1.0 or v0.1.1 stored within a day of year 1 or year 9999 can still make
>   `todo list` fail in some time zones. Find its id with `TZ=UTC todo list`, then remove it with
>   `todo rm <id>`.

The amendment at `6d90912` reaches the code through the next build.
