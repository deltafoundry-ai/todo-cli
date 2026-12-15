# Close packet — todo-56-4

**Build:** `todo-56-4`, planned from SD-01 Todo CLI at `eeed449`. **Not built.**
**Superseded by:** `todo-56-5`, planned at `3e3d1b6` from SD-01 as amended at `ca71577`.
**Closed:** 2026-12-15, by the Project Architect.

The pre-review found values the contract stated that no test or gate step could see. The Operator
chose to amend SD-01 before building, rather than build this plan and amend at its close. So this
build has no milestones run, no retrospective, no declarations, no operator-review pauses, no gate
and no build review.

## Plan-review findings (`AR_MODE1_PREREVIEW_todo-56-4.md`)

| finding | answer |
|---|---|
| SD01-1 (MED) `DUE` local time unguarded | **amended** `ca71577`: §5.3 fixed zone, §7.1 #23 |
| SD01-2 (MED) `!` marker unguarded | **amended** `ca71577`: §7.1 #24 |
| SD01-3 (MED) stored form unguarded; §6 named the wrong carrier | **amended** `ca71577`: §7.1 #11, §6; `.architect.md` reason corrected |
| SD01-4 (LOW) `TaskStore` lifecycle | **amended** `ca71577`: §4.3, §7.1 #16 |
| SD01-5 (LOW) zone-dependent guards, default `now` | **amended** `ca71577`: §7.1 #1, #9, #13 |
| SD01-6 (LOW) width rules | **amended** `ca71577`: §7.1 #25 |
| SD01-7 (LOW) `created_at` default | **amended** `ca71577`: §7.1 #4. The coding-persona edit is **declined**: it is the framework's copy, and #4 catches the habit |
| SD01-8 (LOW) traceback-rule scope | **amended** `ca71577`: §6, §7.1 #30 |
| SD01-9 (LOW) "no other modules" | **amended** `ca71577`: golden M2, §7.2 step 7 |
| SD01-10 (LOW) parser display literals | **amended** `ca71577`: §7.1 #31 |
| Prediction: placeholder `id` in `add` | **declined**: interior and unobservable |
| R-1 (MED) README names the `test` extra | **amended** `3dc3a00` (README, not the directive) |

Nothing is deferred.
