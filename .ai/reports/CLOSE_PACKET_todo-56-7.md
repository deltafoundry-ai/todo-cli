# Close packet — todo-56-7

**Build:** `todo-56-7`, planned from SD-01 Todo CLI at `fc0536c`, then hand-edited to `239d476`
(`e208603`). Built in 2 milestones (`939be69`, `4d8e8c2`).
**Gate:** `GATE_SD_01_Todo_CLI_todo-56-7.md`, **PASS**, all 22 rows.
**Reviews:**
- `AR_MODE1_PREREVIEW_todo-56-7.md`: 2 LOW, amended before the build.
- `AR_MODE2_BUILDREVIEW_todo-56-7.md`: 2 LOW. The build reproduces the contract.

**Declarations:** `DECLARATIONS_todo-56-7.md`.
**Amendments:** SD-01 at `239d476` (before the build) and at `a3572ae` (this close); the README at
`46b647c`. Each was decided by the Operator, and the reasons are in `.architect.md` and the commits.
**Closed:** 2026-12-16, by the Project Architect.

## Operator-review pauses

None. The Foreman's state records none, and neither retrospective requests one.

## Declarations and retrospective lines

| item | answer |
|---|---|
| M1, M2 declarations | none declared; the build review followed both milestones' internal choices and found none a caller can see |
| M1 future improvement: `pytest-asyncio` | **declined**: the tests use `asyncio.run`, which the `dev` extra supports (as at todo-56-5 and todo-56-6) |
| M2 future improvement: §4.4 was not available to Phase 1 | **declined**: by design a coding agent sees its milestone, not the contract; M2 and its carried text restated every literal the code needs, and the review found them all equal to the contract |
| M2 future improvement: `run`'s unreachable last `raise` | **declined**: unreachable through `main`, and the contract is silent on it (kind 3; O4) |

## Plan warnings (`PLAN_WARNINGS_todo-56-7.md`)

| item | answer |
|---|---|
| W-1 M2 cites §7.1 for tests #17–#34 its carried text does not hold | **declined** (a false positive in effect): the same file's acceptance criteria hold them verbatim; the build named its tests by §7.1's numbers and the review counted all 34 by property |

## Plan review (`AR_MODE1_PREREVIEW_todo-56-7.md`)

| finding | answer |
|---|---|
| SD01-21 (LOW) no naive value reaches B1's margin | **amended** `239d476` (#33's naive `0001-01-02T01:00`; §4.4 names the instant `ensure_utc` gives), carried by `e208603`; the build review killed the naive-as-UTC mutant (P1-06) |
| SD01-22 (LOW) M2 lost §4.4's example table | **amended** `239d476` (the golden quotes it), carried by `e208603`; the build's #22 compares with the literal and kills the `DUE`-width mutant (P1-13) |
| observation: naive values on `9999-12-31` are refused in every zone | **declined**: §4.4 refuses what `ensure_utc` cannot convert (as at todo-56-6) |
| observation: the upper bound to the microsecond | **amended** `a3572ae`, after the build review reproduced it (O3 below) |
| observation: rows stored by v0.1.0 or v0.1.1 | **declined**: not migrated, as decided at `7433311`; a release note (O2 below) |

## Build review (`AR_MODE2_BUILDREVIEW_todo-56-7.md`)

| finding | answer |
|---|---|
| AR4-1 (LOW) the database error's one line is guarded only by the oracle | **amended** `a3572ae`: #20 and gate step 4 require one line ending in `\n`; §6 no longer cites #33 for the one-line rule. Re-applying the oracle's `test_unusable_database` beside the promoted suite is **declined**: `tests/` is build-owned, and release refuses a change after promotion. The property is unguarded from v0.1.2 until the next build |
| AR4-2 (LOW) the README's closed-output exit status is contradicted by `--help` | **amended** `46b647c`: the README now says "closed while `todo` prints a command's result", as §4.4 scopes it |
| O1 the id guard's order against the store's opening | **declined**: kind 3, as at todo-56-6; §4.4 says only that the store does not see the id |
| O2 rows already stored inside the margin | **declined** as a code or directive change (Operator's decision at `7433311`); the Operator chose a release note, below |
| O3 the upper bound to the microsecond (P2-01 survived) | **amended** `a3572ae`: #26 accepts `9999-12-30T23:59:59.999999Z` |
| O4 `run`'s unreachable last line | **declined**: kind 3, contract silent |
| O5 the promoted suite gains the title-sort guard | no action: it is AR3-2's guard, restored as `7433311` intended |

Nothing is deferred.

## Watch items

The build review closed SD01-21 and SD01-22 by killed mutants and cleared the brief's watch items
by ground truth. None is carried forward.

## For the release

Against the release blockers:
- **The gate passed.**
- **No finding says the code breaks the contract.** AR4-1 is a guard gap in the contract, and
  AR4-2 is the README's.
- **Nothing is deferred.**
- **The README** contradicted the build on one line (AR4-2), now narrowed at `46b647c`. Its
  exit-status line already gives `2` for a due time out of range, which B1 widens without
  contradicting.

So `todo-56-7` may be promoted and released as **v0.1.2** (`fc0536c`).

**A release note for the Operator** (O2), to use when publishing, not in the README:

> A due time that v0.1.0 or v0.1.1 stored within a day of year 1 or year 9999 can still make
> `todo list` fail in some time zones. Find its id with `TZ=UTC todo list`, then remove it with
> `todo rm <id>`. Marking it done does not help.

The amendment at `a3572ae` changes no behaviour. It reaches the tests and the gate through the
next build.
