# Plan warnings — todo-56-8

**Build:** `todo-56-8`, planned from SD-01 Todo CLI at this repository's commit `d5f22cf` (the
build's plan commit `6065ccd`). The directive there is as amended at `a3572ae` and `225cb3e`;
`d5f22cf` changed only the version. 2 milestones. Hand-edited after the pre-review at `a1cbd89`, to
carry `79d5b8f`, so the plan source is now `79d5b8f`.
**Recorded:** 2026-12-16, by the Project Architect.

## How the warnings were read

`deltactl plan` prints the planner's detector warnings to its terminal and keeps no copy. The five
detectors were replayed with the framework's own code (`app.core.agents.engineering` at framework
commit `57b9c7c`), in the order `LSEAgent.execute` calls them, on the plan as `plan` wrote it.

| detector | at `6065ccd` |
|---|---|
| `_warn_uncovered_sections` | none |
| `_warn_strip_casualties` | none |
| `_warn_dropped_must_carries` | none (the golden names no tests, see below) |
| `_warn_absence_prescriptions` | none |
| `_warn_false_carried_citations` | **1**, W-1 below |

`MILESTONE_PLAN_SD_01_Todo_CLI.md` is byte-identical to the golden. Each milestone's carried text
is byte-identical to what `_carry_appendices` produces from the directive at `d5f22cf`.

## W-1 — M1 cites §7.1 for the tests it implements

> Milestone 1 cites the carried section for text it does not hold (the coding agent never sees
> it): line 127: `The milestone delivery must pass all sixteen REQUIRED tests specified in
> Contract §7.1 #1–#16:`

**A false positive in effect**, the same shape as todo-56-7's W-1, this time in M1. The line
introduces M1's Acceptance Criteria 1–16, which follow it in the same file and are §7.1's #1–#16,
in order and complete. Its numbers and M1's local numbers coincide.

**Disposition: accepted without a hand edit.** Nothing is missing from what the coding agent sees.

## After the hand-edit `a1cbd89`

The pre-review's SD01-23 was amended at `79d5b8f` (decided by the Operator), with §6's platform
wording. The Project Architect carried it into the plan with the Operator's approval:
- M2's AC17 became §7.1's amended #33, which also refuses `1000-01-01T23:59:59.999999Z`;
- M2's carried text and the plan file were replaced with the planner's output from the amended
  golden.

M1 is unchanged, and §6's new wording reached no milestone's text. Replayed after the edit:
- the five detectors give the same single warning, W-1, on the same line;
- the plan file is byte-identical to the amended golden;
- both carried sections are byte-identical to what `_carry_appendices` produces;
- §7.1's items match the acceptance criteria as before: #33 verbatim, and the same four
  restatements (#20, #22, #23, #26);
- `read_plan_source` resolves the plan source to `79d5b8f`.

## Checked by hand

- **§7.1's 34 tests are all in the plan.** M1's acceptance criteria are #1–#16 and M2's are
  #17–#34. Compared item by item with §7.1, by script, after collapsing whitespace: 30 are verbatim.
  The other four restate their item without changing what it asserts:
  - #20 says "contains no `Traceback`" for "holds no `Traceback`", and keeps "one line ending in
    `\n`" (the `a3572ae` amendment);
  - #22 writes §4.4's table out in a fenced block in place of "§4.4's example table". Its three
    lines, dedented, are byte-identical to §4.4's block;
  - #23 adds "(`Etc/GMT-2`)" to "the fixed zone", as in todo-56-7;
  - #26 says "a datetime" for "a value" twice.
- **The amendment `225cb3e` is in the plan.** M2's `iso_datetime` rule refuses a UTC instant, as
  `ensure_utc` returns it, before `1000-01-02T00:00:00+00:00`. AC10 (#26) accepts
  `1000-01-02T00:00:00Z`, and AC17 (#33) refuses `1000-01-01T23:59:59Z` and the naive
  `1000-01-02T01:00`, beside `0001-01-01T00:30`. M2's carried text holds the same bound and values.
- **The amendment `a3572ae` is in the plan.** AC4 (#20) asks for one line ending in `\n`. AC10
  (#26) accepts `9999-12-30T23:59:59.999999Z`. The golden's error-line must-carry, carried in M2,
  says the prefix is asserted on that one line.
- **The version.** The tree holds `version = "0.1.3"`. M1 leaves `pyproject.toml` byte for byte as
  the tree holds it, version included.

## The dropped-must-carry detector's blind spot

It checks only the test names a golden bullet carries, and SD-01's golden prescribes every required
test by property. So its silence is not coverage. The count above was made by hand.
