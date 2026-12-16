# Plan warnings — todo-56-10

**Build:** `todo-56-10`, planned from SD-01 Todo CLI at this repository's commit `cbf4423` (the
build's plan commit `f540bf5`). The directive there is as amended at `6d90912` and `cbf4423`. 2
milestones. Hand-edited after the pre-review at `cd45c74`, to carry `861448a`, so the plan source
is now `861448a`.
`todo-56-9`, planned from `35d1083`, was not built: `cbf4423` changes `pyproject.toml`, which a
build keeps from its first commit.
**Recorded:** 2026-12-16, by the Project Architect.

## How the warnings were read

`deltactl plan` prints the planner's detector warnings to its terminal and keeps no copy. The five
detectors were replayed with the framework's own code (`app.core.agents.engineering` at framework
commit `57b9c7c`), in the order `LSEAgent.execute` calls them, on the plan as `plan` wrote it.

| detector | at `f540bf5` |
|---|---|
| `_warn_uncovered_sections` | none |
| `_warn_strip_casualties` | none |
| `_warn_dropped_must_carries` | none (the golden names no tests, see below) |
| `_warn_absence_prescriptions` | none |
| `_warn_false_carried_citations` | none |

`MILESTONE_PLAN_SD_01_Todo_CLI.md` is byte-identical to the golden. Each milestone's carried text
is byte-identical to what `_carry_appendices` produces from the directive at `cbf4423`. The
directive-level detectors are clean. There is nothing to disposition.

## Checked by hand

- **§7.1's 34 tests are all in the plan.** M1's acceptance criteria are #1–#16 and M2's are
  #17–#34. They were compared item by item with §7.1, by script, after collapsing whitespace.
  - **The labels.** Each of M2's criteria opens with a bold label that names its §7.1 number, for
    example `**Missing task id error (#18):**`. The labels were set aside for the comparison, and
    every one names the right item.
  - **Verbatim:** 25 of the 34, including all 16 of M1's.
  - **Restated without changing what they assert:** nine. (This record first said 26 and eight,
    a miscount: the list below always named nine.)
    - #19 and #33 add a full stop after the literal `` `No tasks.` ``, outside its backticks.
    - #24, #26, #30, #31 and #32 add a serial comma. #31 also puts a colon for a comma.
    - #23 adds "(`Etc/GMT-2`)" to "the fixed zone", as §5.3 names it.
    - #22 writes §4.4's example table out in a fenced block in place of "§4.4's example table". Its
      three lines, dedented, are byte-identical to §4.4's block.
- **The amendment `cbf4423` is in the plan.**
  - **The failure rule.** M1's `__aenter__` rule ("Thread Cleanup Guarantee") covers a failure in
    opening, executing the schema or committing. It closes the connection first, then joins
    `connection._thread` off the loop, then re-raises. This is §4.3's rule, and it closes the
    todo-56-9 widening (SD01-24). M1 also lists "Do NOT leave `aiosqlite` worker threads running
    when connection initialization fails". It is the plan's own wording. #16 and the carried
    must-carry hold it.
  - **#16.** AC16 is §7.1's amended #16 verbatim: the slowed worker and the file holding
    `not a database\n`.
  - **`__main__.py`.** M2's entry-point section states its five lines one by one, and says nothing
    else is permitted. Its carried text holds the golden's new must-carry (SD01-26).
  - **The pin.** M1 names `aiosqlite>=0.22` and leaves `pyproject.toml` byte for byte as the tree
    holds it. The build's `pyproject.toml` and its first commit's copy are both byte-identical to
    this repository's. The build's `.venv` has aiosqlite 0.22.1 (SD01-25).
- **The amendment `6d90912` is in the plan.** M2's AC2 (#18) holds the `CliError` subclass clause,
  and M2 defines `class CliError(Exception)`.
- **The version.** The tree holds `version = "0.1.4"`. The installed package reports `0.1.4`.

## After the hand-edit `cd45c74`

The pre-review's SD01-27 was amended at `861448a`, decided by the Operator. The Project Architect
carried it into the plan, with the Operator's approval:
- M1's AC16 became §7.1's amended #16, which adds a third clause: a slowed open, cancelled after
  `0.05` s, raises `asyncio.CancelledError` and leaves no thread but the main thread alive;
- M1's "Thread Cleanup Guarantee" names any exception, `BaseException` included, as §4.3 now does;
- M1's carried text and the plan file were replaced with the planner's output from the amended
  golden.

M2 is unchanged. Replayed after the edit:
- the five detectors give no warnings;
- the plan file is byte-identical to the amended golden;
- both carried sections are byte-identical to what `_carry_appendices` produces;
- AC16 is §7.1's #16 verbatim, and the other criteria compare as before;
- `read_plan_source` resolves the plan source to `861448a`.

## The dropped-must-carry detector's blind spot

It checks only the test names a golden bullet carries. SD-01's golden prescribes every REQUIRED test
by property, so the detector's silence is not coverage. The count above was made by hand.
