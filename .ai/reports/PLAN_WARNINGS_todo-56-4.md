# Plan warnings — todo-56-4

**Build:** `todo-56-4`, planned from SD-01 Todo CLI at this repository's commit `eeed449`
(the build's plan commit `d6aecb6`, `Source-Commit: eeed449`). 2 milestones.
**Recorded:** 2026-12-15, by the Project Architect.

## How the warnings were read

`deltactl plan` prints the planner's detector warnings to its terminal and keeps no copy. The
detectors are deterministic sweeps, so they were replayed with the framework's own code
(`app.core.agents.engineering` at framework commit `57b9c7c`) on the directive at `eeed449` and the
build's milestone files at `d6aecb6`, in the order `LSEAgent.execute` calls them:

| detector | finds | result |
|---|---|---|
| `_warn_uncovered_sections` | contract sections no milestone slice covers | none |
| `_warn_strip_casualties` | regex literals or code spans the `@produces` strip would alter | none |
| `_warn_dropped_must_carries` | golden-named tests a milestone dropped | none (see below) |
| `_warn_absence_prescriptions` | placeholder pins, unmarked absence prescriptions, scoped absences | none |
| `_warn_false_carried_citations` | lines that cite the carried section for text it does not hold; unterminated fences | none |

**Overall:** no detector warnings, so none to disposition; the plan stands as `plan` wrote it,
with no hand edit.

## A blind spot, for the reviewers

`_warn_dropped_must_carries` checks only the test **names** a golden bullet carries. SD-01's golden
prescribes every required test by property, never by name, so the detector had no names to check,
and its silence says nothing about whether the milestones kept the required tests. Each milestone
does end with the directive's own text under `## Carried from the directive`.
