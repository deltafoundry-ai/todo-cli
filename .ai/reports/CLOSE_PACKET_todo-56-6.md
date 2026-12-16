# Close packet — todo-56-6

**Build:** `todo-56-6`, planned from SD-01 Todo CLI at `f10a145`, then hand-edited to `37a2070`
(`91f530f`, `db722d9`). Built in 2 milestones (`4df5118`, `517be1f`).
**Gate:** `GATE_SD_01_Todo_CLI_todo-56-6.md`, **PASS**, all 22 rows.
**Reviews:**
- `AR_MODE1_PREREVIEW_todo-56-6.md`: 1 MED, 5 LOW, amended before the build.
- `AR_MODE2_BUILDREVIEW_todo-56-6.md`: 5 LOW. The build reproduces the contract.

**Declarations:** `DECLARATIONS_todo-56-6.md`.
**Amendments:** SD-01 at `92d507f` and `37a2070` (before the build), and at `7433311` (this close).
Each was decided by the Operator, and the reasons are in `.architect.md`.
**Closed:** 2026-12-16, by the Project Architect.

## Operator-review pauses

None. The Foreman's state records none, and neither retrospective requests one.

## Declarations and retrospective lines

| item | answer |
|---|---|
| M1, M2 declarations | none declared; the build review read the internal choices M1 names and found none a caller can see |
| M1 future improvement: `pytest-asyncio` | **declined**: the tests use `asyncio.run`, which the `dev` extra supports (as at todo-56-5) |
| M2 future improvement: does `iso_datetime` return the value as parsed or converted? | **amended** `7433311`: unconverted, stated in §4.4 and tested directly in #26 (AR3-4) |

## Plan warnings (`PLAN_WARNINGS_todo-56-6.md`)

| item | answer |
|---|---|
| detector warnings | none, before or after either hand-edit |
| the golden said `main` catches `OSError` and prints inside its `try` (found by reading) | **amended** `92d507f`, carried by the hand-edit `91f530f` |
| watch item: M1 rewriting `pyproject.toml` | closed: untouched since the scaffold (build review) |

## Plan review (`AR_MODE1_PREREVIEW_todo-56-6.md`)

| finding | answer |
|---|---|
| SD01-15 (MED) `main`'s "nothing else" untested | **amended** `37a2070` (#30, §6, golden), carried by `db722d9`; the build review killed all three drifts |
| SD01-16 A2's `OverflowError` path | **amended** `37a2070` (#33) |
| SD01-17 A1's lower bound | **amended** `37a2070` (#32) |
| SD01-18 §4.1's files paraphrased in M1 | **amended** `37a2070` (golden carries `__init__.py`; `pyproject.toml` byte for byte), carried by `db722d9` |
| SD01-19 version unread; §4.1 showed `0.1.0` | **amended** `37a2070` (gate step 8 against the first commit; `version = "…"`; `hard-assets.toml` says to bump before `init`) |
| SD01-20 M2 misstated #22's premises | **amended in the plan only** (`db722d9`); no directive change was needed, and a re-plan that repeats them fails loudly against #22's literal. `7433311`'s golden line on #22 now names its premises too |
| observation: a naive value on 0001-01-01 or 9999-12-31 is refused in every zone | **declined**: §4.4 defines the refusal by what `ensure_utc` raises, so the build is right |
| observation: the order of A1's guard and the store's opening | **declined**: kind 3, no caller sees it |
| observation: `%Y` padding on other platforms | **declined**: out of scope for this host-direct project |

## Build review (`AR_MODE2_BUILDREVIEW_todo-56-6.md`)

| finding | answer |
|---|---|
| AR3-1 an accepted due time can break every later `list` | **amended** `7433311`: Operator's choice, a day's margin at both ends, refused while parsing (§4.4, §6, #26, #33) |
| AR3-2 #22 bypasses `main`; a guard promotion loses | **amended** `7433311`: #22 through `main`, and the golden quotes the preamble. Re-applying the oracle's test beside the promoted suite is **declined**: `tests/` is build-owned, and release refuses a change after promotion. Gate step 3 guards the property until the next build |
| AR3-3 three §4.2 properties only unrequired tests guard | **amended** `7433311` (#1, #2) |
| AR3-4 `iso_datetime`'s return value unguarded | **amended** `7433311` (§4.4, #26, golden) |
| AR3-5 gate step 8 compared text | **amended** `7433311` (step 8 reads bytes) |
| observation: the overdue tie is equivalent on SQLite 3.54.1 | **declined**: #12 keeps its tie, as a guard on any engine that scans differently |
| observation: A4, no `__name__` guard in `cli.py` | **declined**: as A4 allows; kind 3 |
| observation: `todo --help` into a closed pipe exits `120` | **amended** `7433311`: §4.4's exit line says "while `main` prints" |
| observation: `test_id_guard_skips_store` | **declined**: harmless, and pins a kind-3 silence |
| observation: adopt `test_package_layout` | **declined**: gate step 7 holds the property, and the test would fail on any non-module file |
| observation: v0.1.0's suite writes `todo.db` under one regression | **declined**: moot, the promoted suite becomes the build's, whose #27 has no such defect |
| observation: A2's boundaries in four zones | no action: the AR3-1 amendment covers the neighbouring gap |

Nothing is deferred.

## Watch items

The build review closed SD01-12 and SD01-15 to SD01-20, AR2-1 to AR2-7, the brief's five watch items
and the plan-warnings item, each by a killed mutant or by reading. It cleared the tie-order item by
ground truth. None is carried forward.

## For the release

Against the release blockers:
- **The gate passed.**
- **No finding says the code breaks the contract.** AR3-1 is the contract's gap, shared with
  v0.1.0, and the build follows the contract.
- **Nothing is deferred.**
- **The README** still describes v0.1.0's exit statuses. It is updated with this promotion, before
  the release, to the build's behaviour:
  - `1` for an id outside the range;
  - `1` for a closed standard output while printing;
  - `2` for a due time out of range.

So `todo-56-6` may be promoted and released as **v0.1.1** (`f10a145`).

The amendment at `7433311` changes behaviour only at the extremes of the due-time range. It
reaches the code through the next build, and the README describes it with that build's promotion.
