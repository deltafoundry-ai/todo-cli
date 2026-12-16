# Plan warnings — todo-56-6

**Build:** `todo-56-6`, planned from SD-01 Todo CLI at this repository's commit `f10a145` (the
build's plan commit `d6ea06f`), then hand-edited at `91f530f` to carry the golden amendment
`92d507f`. The plan source is now `92d507f`. 2 milestones.
**Recorded:** 2026-12-15, by the Project Architect.

## This plan replaces an earlier one

`todo-56-6` was first scaffolded and planned from `388453f` (plan commit `a7c5c11`). That tree held
`version = "0.1.0"`, the version already released, and SD-01 §4.1 keeps the version the tree holds.
After the bump to 0.1.1 at `f10a145`, the Operator had the build moved aside, re-scaffolded and
re-planned. The earlier plan was never run. Its one detector warning, a false positive on M1's
citation of §4.1, does not recur here.

## How the warnings were read

`deltactl plan` prints the planner's detector warnings to its terminal and keeps no copy. The five
detectors were replayed with the framework's own code (`app.core.agents.engineering` at framework
commit `57b9c7c`), in the order `LSEAgent.execute` calls them. They ran once on the plan as `plan`
wrote it (directive at `f10a145`), and again after the hand-edit (directive at `92d507f`).

| detector | at `d6ea06f` | at `91f530f` |
|---|---|---|
| `_warn_uncovered_sections` | none | none |
| `_warn_strip_casualties` | none | none |
| `_warn_dropped_must_carries` | none (the golden names no tests, see below) | none |
| `_warn_absence_prescriptions` | none | none |
| `_warn_false_carried_citations` | none | none |

**No warning to disposition.**

## Found by reading: the golden contradicted §4.4 (amended, hand-edited)

M2's carried text is copied verbatim from the golden and governs M2's specification where they
differ. It held two lines that `4141bab` should have changed:
- "`main` catches only `CliError`, `sqlite3.Error` and `OSError`". §4.4 dropped the `OSError` arm,
  and the same bullet says further up that `main` "does not catch `OSError`".
- "a synchronous `main` … that runs `print(asyncio.run(run(args)))`". That is the shape before
  `4141bab`. §4.4 now prints outside the database `try`, with `flush=True`.

No gate step catches a kept `OSError` arm, and #30 passes with one. **Disposition:** the golden
was amended at `92d507f` (decided by the Operator). The Project Architect then carried it into the
plan with the Operator's approval, in the `plan:` hand-edit `91f530f`. That commit replaces the two
passages in `MILESTONE_2.md`'s carried section and in `MILESTONE_PLAN_SD_01_Todo_CLI.md`.
Verified after the hand-edit:
- the plan file is byte-identical to the amended golden;
- M2's carried text is byte-identical to what `_carry_appendices` produces from the amended golden;
- M1's carried text is unchanged;
- M2's synthesized specification, which already matched §4.4, is unchanged;
- `read_plan_source` resolves the plan source to `92d507f`.

## Checked by hand

- **§7.1's 34 tests are all in the plan.** M1's acceptance criteria are #1–#16 and M2's are
  #17–#34. Compared with §7.1 item by item, M2's are verbatim. M1's differ only where they spell
  out "the fixed zone" as "the fixed zone (`Etc/GMT-2`)", which is accurate.
- **The three behaviour changes of `4141bab`** are in M2's specification as §4.4 states them:
  - the out-of-range id is `CliError` before the store sees it;
  - `iso_datetime` refuses an unconvertible due time;
  - `print(output, flush=True)` sits outside the `try`, with the `BrokenPipeError` arm and its
    `os.dup2` recipe.
- **The version.** The tree holds `version = "0.1.1"`, and the build's `.venv` reports 0.1.1. Both
  milestones leave the version alone: M1's specification ("do not … alter `version`") and its
  carried must-carry. Neither now pins `0.1.0`.
- **`pyproject.toml` as bytes.** The tree's file is byte-identical to §4.1's block except for the
  version line, as gate step 8 requires. M1's specification lists the values with each array on one
  line and without "exactly". Its carried text says "exactly as §4.1 gives it", and the file M1 is
  told to leave is already exact. **Watch item:** M1 rewriting `pyproject.toml` would fail gate
  step 8. That FAIL is the guard; nothing to amend.

## The dropped-must-carry detector's blind spot

It checks only test names that a golden bullet carries, and SD-01's golden prescribes every
required test by property. So its silence is not coverage. The count above was made by hand.
