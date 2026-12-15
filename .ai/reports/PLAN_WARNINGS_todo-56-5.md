# Plan warnings — todo-56-5

**Build:** `todo-56-5`, planned from SD-01 Todo CLI at this repository's commit `3e3d1b6` (the
build's plan commit `bcf1af5`). 2 milestones. The directive is as amended at `ca71577` and has not
changed since.
**Recorded:** 2026-12-15, by the Project Architect.

## How the warnings were read

`deltactl plan` prints the planner's detector warnings to its terminal and keeps no copy. The five
detectors were replayed with the framework's own code (`app.core.agents.engineering` at framework
commit `57b9c7c`) on the directive at `3e3d1b6` and the build's milestones at `bcf1af5`, in the
order `LSEAgent.execute` calls them.

| detector | result |
|---|---|
| `_warn_uncovered_sections` | none |
| `_warn_strip_casualties` | none |
| `_warn_dropped_must_carries` | none (the golden names no tests, see below) |
| `_warn_absence_prescriptions` | none |
| `_warn_false_carried_citations` | **1**, W-1 below |

`MILESTONE_PLAN_SD_01_Todo_CLI.md` is byte-identical to the golden, and each milestone ends with
the directive's own text under `## Carried from the directive`.

## W-1 — M1 cites Contract §2 for a list it does not hold

> Milestone 1 cites the carried section for text it does not hold (the coding agent never sees
> it): line 58: `The package directory src/todo/ must not contain any auxiliary modules beyond the
> five defined in Contract §2.`

**True positive.** M1 names three of the five modules (`__init__.py`, `models.py`, `storage.py`)
and never `cli.py` or `__main__.py`, and its coding agent cannot read the contract. The planner
drew the line from §6's "a module beyond §2's list", which states the rule by reference.

**Disposition: accepted without a hand edit.**
- M1 writes only its three modules, so the rule's missing names constrain nothing M1 does.
- M2, which owns the rule, states it in full with all five names (its line 99 and its carried
  golden must-carry), and §7.2 step 7 checks it after the build.
- The risk left is that M1 guards the rule with a test over `src/todo/` that a later milestone
  breaks. The coding persona forbids a closed-set assertion the spec does not prescribe by value.
  **Mode 2 watch item:** M1's tests hold no closed-set check of `src/todo/`.
- **Proposed amendment, for the close packet:** §6's bullet names the five modules itself, so any
  milestone that carries the rule carries its list.

## The dropped-must-carry detector's blind spot

It checks only test names a golden bullet carries, and SD-01's golden prescribes every required
test by property. Its silence is not coverage; count the required tests against §7.1 by hand.
