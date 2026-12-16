# Plan warnings — todo-56-9

**Build:** `todo-56-9`, planned from SD-01 Todo CLI at this repository's commit `35d1083` (the
build's plan commit `f0d2374`). The directive there is as amended at `6d90912`; `35d1083` changed
only the version. 2 milestones. No hand edit; `read_plan_source` resolves the plan source to
`35d1083`.
**Recorded:** 2026-12-16, by the Project Architect.

## How the warnings were read

`deltactl plan` prints the planner's detector warnings to its terminal and keeps no copy. The five
detectors were replayed with the framework's own code (`app.core.agents.engineering` at framework
commit `57b9c7c`), in the order `LSEAgent.execute` calls them, on the plan as `plan` wrote it.

| detector | at `f0d2374` |
|---|---|
| `_warn_uncovered_sections` | none |
| `_warn_strip_casualties` | none |
| `_warn_dropped_must_carries` | none (the golden names no tests, see below) |
| `_warn_absence_prescriptions` | none |
| `_warn_false_carried_citations` | none |

`MILESTONE_PLAN_SD_01_Todo_CLI.md` is byte-identical to the golden. Each milestone's carried text
is byte-identical to what `_carry_appendices` produces from the directive at `35d1083`. The
directive-level detectors are clean.

There is nothing to disposition. Last build's W-1, the line introducing M1's criteria, is not
raised this time.

## Checked by hand

- **§7.1's 34 tests are all in the plan.** M1's acceptance criteria are #1–#16 and M2's are
  #17–#34. Compared item by item with §7.1, by script, after collapsing whitespace: 31 are verbatim.
  The other three restate their item without changing what it asserts:
  - #1 and #23 add "(`Etc/GMT-2`)" to "the fixed zone", as §5.3 names it;
  - #22 says "set via §5.3 fixture" for "set as §5.3 sets the fixed zone", and "the Contract §4.4
    example table" for "§4.4's example table".

  #20 and #26, restated last build, are verbatim this time.
- **The amendment `6d90912` is in the plan.**
  - AC16 (#16) is §7.1's amended item verbatim: the worker's queue slowed by `0.3` s, a failed open
    raising `sqlite3.Error`, and no thread but the main thread alive afterwards.
  - M1's Storage Layer specification states the rule ("Worker Thread Clean-up on Failure"), and its
    carried text holds the golden's new must-carry.
  - M2's AC2 (#18) adds that `CliError` is a subclass of `Exception`. M2's specification defines
    `class CliError(Exception)`, and its carried text holds the new must-carry.
- **One widening, not a warning.** M1's rule reads "When opening the connection **or initializing**
  fails in `__aenter__`". §4.3 names only the failed open. On an initializing failure the promoted
  store (todo-56-8) awaits the connection's `close()`. aiosqlite 0.22.1's `close()` awaits the
  future of the worker's stop item, after which the worker posts nothing to the loop, so a join
  there waits for a thread that is already ending. It prescribes more than the contract and contradicts nothing.
  **Accepted without a hand edit;** the review brief asks the reviewer to check that path.
- **The version.** The tree holds `version = "0.1.4"`. M1 leaves `pyproject.toml` byte for byte as
  the tree holds it, version included.

## The dropped-must-carry detector's blind spot

It checks only the test names a golden bullet carries, and SD-01's golden prescribes every required
test by property. So its silence is not coverage. The count above was made by hand.
