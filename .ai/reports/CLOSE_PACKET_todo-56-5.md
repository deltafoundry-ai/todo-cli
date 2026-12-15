# Close packet — todo-56-5

**Build:** `todo-56-5`, planned from SD-01 Todo CLI at `3e3d1b6` (as amended at `ca71577`), built in
2 milestones (`28cfc94`, `2a3e575`).
**Gate:** `GATE_SD_01_Todo_CLI_todo-56-5.md`, **PASS**, every row.
**Reviews:** `AR_MODE1_PREREVIEW_todo-56-5.md` (5 LOW), `AR_MODE2_BUILDREVIEW_todo-56-5.md` (7 LOW;
the build reproduces the contract faithfully).
**Declarations:** `DECLARATIONS_todo-56-5.md`.
**Amendment:** SD-01 at `4141bab`, decided by the Operator; its reasons are in `.architect.md`.
**Closed:** 2026-12-15, by the Project Architect.

## Operator-review pauses

None. The Foreman's state records none, and neither retrospective requests one.

## Declarations and retrospective lines

| item | answer |
|---|---|
| M1, M2 declarations | none declared; the build review read each internal choice and found none a caller can see |
| M1 future improvement: add `pytest-asyncio` | **declined**: the tests use `asyncio.run`, which the `dev` extra supports |
| M2 future improvement | "None."; nothing to answer |

## Plan warnings (`PLAN_WARNINGS_todo-56-5.md`)

| item | answer |
|---|---|
| W-1 M1 cites §2's module list without holding it | **amended** `4141bab`: §6 names the five modules. Its Mode 2 watch item cleared: no test lists `src/todo/` |

## Plan review (`AR_MODE1_PREREVIEW_todo-56-5.md`)

| finding | answer |
|---|---|
| SD01-10 residual: `prog`, metavars | **amended** `4141bab` (#27, #31), as AR2-2 |
| SD01-11 error texts checked by prefix | **amended** `4141bab` (#17, #20, golden), as AR2-1 |
| SD01-12 §5.3's mechanism not held by M2 | **amended** `4141bab`: §5.3 gives the fixture, teardown order included; the golden restates it for M1 and M2 |
| SD01-13 default-`now` guards host-dependent | **amended** `4141bab` (#2, #13 in the fixed zone), as AR2-3 |
| SD01-14 exact files and the `__main__` guard unread | **amended** `4141bab`: gate step 8; the guard is no longer prescribed. As AR2-7 |
| Question: should §2's list of test files be closed? | **declined**: the build wrote no `conftest.py`, so it is moot |

## Build review (`AR_MODE2_BUILDREVIEW_todo-56-5.md`)

| finding | answer |
|---|---|
| AR2-1 two `@produces` error texts checked in part | **amended** `4141bab` (#17 whole message; #20 prefix through `{path!r}: `; gate step 4) |
| AR2-2 `prog` and metavars unguarded | **amended** `4141bab` (#27, #31; gate step 4) |
| AR2-3 default-`now` guards bite only off UTC | **amended** `4141bab` (#2, #13 in the fixed zone) |
| AR2-4 an id beyond SQLite's range ends in a traceback | **amended** `4141bab`: Operator's choice, an id with no task, exit 1 (§4.4, #32; gate step 4) |
| AR2-5 an out-of-range due time reported as an empty title | **amended** `4141bab`: Operator's choice, refused while parsing, exit 2, `due time out of range` (§4.4, #33) |
| AR2-6 a broken standard output reported as a database error | **amended** `4141bab`: Operator's choice, `print` outside the `try`, quiet exit 1, the `OSError` arm dropped (§4.4, #34) |
| AR2-7 the `__main__` guard, the §4.1 files, strict `<`, `now` at an offset | **amended** `4141bab`: the guard no longer prescribed; gate step 8; #10 extended |
| Observation, kind 4: `__aenter__` closes on a failed schema step | **declined**: no caller tells the difference |
| Observation, kind 3: `rm` as the fall-through, `utcoffset() is None`, `is not None` on `due_at` | **declined**: unreachable through the CLI, or only on a foreign database |
| Observation: #27 could write `todo.db` in the build root under a regression | **amended** `4141bab` (#27 after `monkeypatch.chdir(tmp_path)`) |
| Observation: the overdue tie-break unguarded | **amended** `4141bab` (#12 adds a tie) |

Nothing is deferred.

## Watch items

The build review closed SD01-1 to SD01-9 and SD01-10's help strings, each by a killed mutant, and
cleared W-1. The rest became the findings above, all answered.

## For the release

Against the release blockers: the gate passed; no finding says the code breaks the contract (AR2-4 is
the contract contradicting itself, and the build follows it); nothing is deferred; and the README
describes this build's behaviour, which is v0's. So `todo-56-5` may be promoted and released as it
stands.

The amendment at `4141bab` changes behaviour the README describes: its exit-status line will gain a
closed standard output and an out-of-range due time. The README is updated with the promotion of the
build that implements `4141bab`, not before: until then it describes the promoted code.
