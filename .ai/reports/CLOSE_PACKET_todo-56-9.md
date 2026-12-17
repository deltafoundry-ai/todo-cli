# Close packet — todo-56-9

**Build:** `todo-56-9`, planned from SD-01 Todo CLI at `35d1083` (`f0d2374`). **Set aside
unbuilt:** the Operator never ran it. Its successor, `todo-56-10`, was initialized and planned from
`cbf4423`.
**Why it was set aside:** its plan review found SD01-25, and the amendment for it changes
`pyproject.toml`'s dependency pin. A build keeps `pyproject.toml` from its first commit (`2618b77`
here, which holds `aiosqlite>=0.19`), so neither a `plan:` hand edit nor a re-plan of this build
could carry the pin. A new build carried all three findings without a hand edit.
**Gate, build review, declarations:** none. The build never ran, so there is no code to gate or
review, and no retrospective to harvest.
**Reviews:** `AR_MODE1_PREREVIEW_todo-56-9.md`, with 2 MED, 1 LOW and two observations.
**Amendments:** SD-01 at `cbf4423`, decided by the Operator. The reasons are in `.architect.md` and
the commit.
**Closed:** 2026-12-17, by the Project Architect.

## Operator-review pauses

None: the Foreman never ran.

## Plan warnings (`PLAN_WARNINGS_todo-56-9.md`)

| item | answer |
|---|---|
| detector warnings | none logged |
| M1's widening, "opening the connection **or initializing**", accepted without a hand edit | **overturned** by SD01-24 (below): read literally, the widening admits a build that hangs on a file that is not a database. §4.3 now states the init path itself, at `cbf4423` |

## Plan review (`AR_MODE1_PREREVIEW_todo-56-9.md`)

| finding | answer |
|---|---|
| SD01-24 (MED) the init-failure join admits a build that hangs on a non-database file | **amended** `cbf4423`: §4.3 says close, then join, then re-raise, on any failure in the open, the schema or the commit. #16 gains the `bad.db` clause, and gate step 4 gains the `notes.txt` row. Proven in `todo-56-10`: the build review killed P1-03 to P1-05 with both |
| SD01-25 (MED) `aiosqlite>=0.19` admits versions without `Connection._thread` | **amended** `cbf4423`: `aiosqlite>=0.22` in §4.1 and in `pyproject.toml`. Carried by `todo-56-10`, whose first commit holds the pin. Gate step 8 kills P1-10 there |
| SD01-26 (LOW) `__main__.py` reached M2 only as a paraphrase | **amended** `cbf4423`: gate step 8 compares the file with §4.5's block, and the golden carries the five lines. Proven in `todo-56-10` (P1-09) |
| O-1 no guard that the join runs off the loop | **declined** `cbf4423`: no outcome outside the process changes |
| O-2 the oracle's suite cannot guard C1 | no action: the next promotion gains #16, as the review expected |

Nothing is deferred.

## For the release

Nothing to release: `todo-56-9` has no code and is never promoted. The version bump made for it
(`35d1083`, 0.1.4) went to `todo-56-10`, released as v0.1.4.

The build's directory stays in the framework's `data/`, where the Operator may remove it.
