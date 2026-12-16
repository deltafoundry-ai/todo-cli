# Plan warnings — todo-56-7

**Build:** `todo-56-7`, planned from SD-01 Todo CLI at this repository's commit `fc0536c` (the
build's plan commit `84d3983`). The directive there is as amended at `7433311`; `fc0536c` changed
only the version. 2 milestones. Hand-edited after the pre-review at `e208603`, to carry `239d476`, so the plan source
is now `239d476`.
**Recorded:** 2026-12-16, by the Project Architect.

## How the warnings were read

`deltactl plan` prints the planner's detector warnings to its terminal and keeps no copy. The five
detectors were replayed with the framework's own code (`app.core.agents.engineering` at framework
commit `57b9c7c`), in the order `LSEAgent.execute` calls them, on the plan as `plan` wrote it.

| detector | at `84d3983` |
|---|---|
| `_warn_uncovered_sections` | none |
| `_warn_strip_casualties` | none |
| `_warn_dropped_must_carries` | none (the golden names no tests, see below) |
| `_warn_absence_prescriptions` | none |
| `_warn_false_carried_citations` | **1**, W-1 below |

`MILESTONE_PLAN_SD_01_Todo_CLI.md` is byte-identical to the golden. Each milestone's carried text
is byte-identical to what `_carry_appendices` produces from the directive at `fc0536c`.

## W-1 — M2 cites §7.1 for the tests it implements

> Milestone 2 cites the carried section for text it does not hold (the coding agent never sees
> it): line 124: `Implements tests #17 through #34 from Contract §7.1.`

**A false positive in effect.** The line sits in M2's "CLI Test Suite" specification. M2's carried
text does not hold §7.1, but the same file does: its Acceptance Criteria 1–18 are §7.1's #17–#34,
in order and complete. The coding agent sees every test the line names, numbered locally from 1.
M1 states the same mapping in a form the detector reads ("Authoritative items 1–16 from Contract
§7.1"), and todo-56-6's M2 named the range as acceptance criteria. Both passed.

**Disposition: accepted without a hand edit.** The only gap is the numbering: a test named for
§7.1's number and one named for M2's local number guard the same property. Nothing to amend: the
golden prescribes by property, never by number, and this line is the synthesizer's.

## After the hand-edit `e208603`

The pre-review's SD01-21 and SD01-22 were amended at `239d476` (decided by the Operator). The
Project Architect carried them into the plan with the Operator's approval:
- M2's AC17 became §7.1's amended #33;
- M2's `iso_datetime` rule now names the instant as the one `ensure_utc` gives;
- M2's carried text and the plan file were replaced with the planner's output from the amended
  golden.

M1 is unchanged. Replayed after the edit:
- the five detectors give the same single warning, W-1, on the same line;
- the plan file is byte-identical to the amended golden;
- both carried sections are byte-identical to what `_carry_appendices` produces;
- §7.1's 34 items match the acceptance criteria as before (33 verbatim, #23 annotated);
- `read_plan_source` resolves the plan source to `239d476`.

## Checked by hand

- **§7.1's 34 tests are all in the plan.** M1's acceptance criteria are #1–#16 and M2's are
  #17–#34. Compared item by item with §7.1, by script, after collapsing whitespace: 33 are verbatim.
  #23 writes "the fixed zone" as "the fixed zone (`Etc/GMT-2`)", which is accurate.
- **The amendment `7433311` is in the plan.**
  - M2's `iso_datetime` specification refuses a UTC instant before `0001-01-02T00:00:00+00:00` or
    not before `9999-12-31T00:00:00+00:00` with `due time out of range: {text!r}`. It returns
    `fromisoformat` unconverted, as §4.4 now says.
  - M2's exit-status line scopes the quiet `1` to standard output "closed by reader during
    `print`".
  - The amended #1, #2, #22, #26 and #33 are among the verbatim acceptance criteria. #22 runs
    through `main` in the zone `UTC`. M2's carried text quotes §7.1's "each through `main([...])`"
    preamble.
- **The version.** The tree holds `version = "0.1.2"`. M1's specification and its carried
  must-carry both leave `pyproject.toml` byte for byte as the tree holds it, version included.

## The dropped-must-carry detector's blind spot

It checks only the test names a golden bullet carries, and SD-01's golden prescribes every required
test by property. So its silence is not coverage. The count above was made by hand.
