# Adversarial Review, Mode 1 (pre-build): todo-56-7

**Build:** `todo-56-7`, the third build of `todo` to run, to be released as v0.1.2. It implements
SD-01 Todo CLI as amended at `7433311`, planned at satellite commit `fc0536c` (plan commit
`84d3983`). There is no hand-edit, so the plan source is `fc0536c`. 2 milestones.

**Read:**
- the brief `REVIEW_BRIEF_todo-56-7.md`;
- SD-01's contract, golden and `.architect.md`;
- `PLAN_WARNINGS_todo-56-7.md`;
- `CLOSE_PACKET_todo-56-6.md`, and the layout of `AR_MODE1_PREREVIEW_todo-56-6.md`;
- the build's `MILESTONE_1.md`, `MILESTONE_2.md`, `MILESTONE_PLAN_SD_01_Todo_CLI.md`,
  `.ai/synthesis/INDEX.md` and `MILESTONE_2.prompt.md`;
- todo-56-6's as-built `MILESTONE_2.md` (`.ai/reports/builds/todo-56-6/`), for comparison;
- the oracle (`todo-56-6`: the satellite's `src/todo/cli.py`, `models.py` and `tests/`);
- the satellite `README.md`;
- the build tree's `pyproject.toml`, `README.md`, git log and `.ai/source_root`.

**Probes** ran host-direct on a host whose zone is CST (`-0600`), under a fixed `TZ` wherever a
result depends on it. Each used scratch files under the session scratchpad:
- a prototype of §4.4's `iso_datetime` exactly as stated, alongside a drifted variant, over 15 inputs
  in six zones (`Etc/GMT-2`, `UTC`, `Etc/GMT+2`, `Etc/GMT-14`, `Etc/GMT+12`, `America/Chicago`).
  It ran on the build's `.venv/bin/python -I`;
- the oracle's installed `todo` (v0.1.1, the satellite's `.venv`), run against scratch databases
  seeded with due times at the ends of the range;
- a scratch copy of the oracle's `cli.py` with one mutation in `format_tasks`;
- a script comparing every backticked literal and fenced block of §4.1–§4.5 and §5.3 with the
  milestone that covers it, and §7.1's 34 items with the milestones' acceptance criteria.

Nothing in the build or the satellite was changed apart from this report.

## Summary

The plan carries the contract faithfully, and the amendment `7433311` reaches it in full. §7.1's 34
tests are M1's and M2's acceptance criteria: 33 verbatim, and #23 with an accurate annotation.
`pyproject.toml` holds `0.1.2` and matches §4.1 byte for byte apart from that line.

There are two findings, both LOW. Each is a place where a plausible build stays green and departs
from what the contract states:

- **SD01-21:** B1's margin is tested only with aware values. A naive due time inside the margin
  reaches no REQUIRED case, and a build that compares a naive value as if it were UTC passes every
  test and every gate step. That build re-admits AR3-1's traceback.
- **SD01-22:** M2 lost §4.4's example table, which todo-56-6's M2 held. #22 asserts "exactly §4.4's
  example table" against text the coder cannot see. This build has gate step 3 as a backstop, but
  the promoted suite's #22 may not compare against the literal.

W-1's local numbering costs nothing in behaviour (answered below).

**Behavior-axis verdict (predictive): findings.** 2 LOW (SD01-21, SD01-22), neither blocking. Both
can be closed before the build by a contract and golden edit. Otherwise they become Mode 2 mutants.

## Answers to the brief's watch items

1. **B1's four boundary instants.** §4.4, and M2 (line 22 and the carried text), compare the
   **UTC instant after `ensure_utc`** with two bounds. `0001-01-02T00:00:00+00:00` is accepted
   (the comparison is "before"). `9999-12-31T00:00:00+00:00` is refused (the comparison is "not
   before"). The four `Z` instants of #26 and #33 pin both bounds to the second. With §4.4 run
   exactly as stated, in `Etc/GMT-2`, by probe:
   - **Lower end:**
     - the naive `0001-01-02T00:00` and `0001-01-02T01:00` are **refused** by the margin (UTC
       `0001-01-01T22:00Z` and `23:00Z`);
     - the naive `0001-01-02T03:00` is **accepted** (UTC `01:00Z`).
   - **Upper end:**
     - any naive value on `9999-12-31` is **refused by conversion**: `ensure_utc` raises
       `ValueError` in all six zones, `UTC` included;
     - the naive `9999-12-30T23:00` is **accepted** in `Etc/GMT-2` (UTC `21:00Z`) and **refused** in
       `Etc/GMT+2` (UTC `9999-12-31T01:00Z`).

   So a naive value at either end is refused or accepted as §4.4 says, *provided the build compares
   the converted instant*. No REQUIRED case is a naive value that reaches the margin check: #33's
   only naive value, `0001-01-01T00:30`, is refused earlier, by conversion. A build that compares a
   naive value's wall clock fails nowhere: **SD01-21**. The build's own comparison is Mode 2's to
   read.
2. **The order of B1's checks.** M2 prescribes both conversion arms in one clause: "`ensure_utc`
   … raises `ValueError` or `OverflowError`" (line 22; carried lines 199–206). REQUIRED cases guard
   both:
   - #33's `0001-01-01T00:30` reaches the `ValueError` arm;
   - #33's `9999-12-31T23:30:00-01:00` reaches the `OverflowError` arm;
   - leaving either out ends in a traceback or in the wrong message, and #33 fails.

   The ISO-8601 message comes first in M2's order, and #17 and gate step 4 pin it whole. A single
   `try` that maps both failures to one message fails #17 (or #33, the other way round). The margin
   check cannot run before `fromisoformat`. **Clean** as planned; Mode 2 mutates both arms (part 1).
3. **Rows already stored.** The build will still break on them. With the oracle (v0.1.1) on a
   database holding `9999-12-31T23:00:00.000000+00:00`, `todo list` prints the table under `UTC` and
   `Etc/GMT+2`, and ends in `OverflowError: date value out of range` under `Etc/GMT-2`. A row at
   `0001-01-01T05:00Z` does the same under `Etc/GMT+12`. B1 changes only `iso_datetime`, and §4.4
   prescribes `DUE` as `due_at.astimezone()` with no fallback. Every contract-faithful build
   therefore behaves the same.
   - **Grade:** kind 2 (a traceback from `list`).
   - **Not a gap left by accident:** `.architect.md` (2026-12-16) records the Operator's decision
     that "rows that v0.1.0 or v0.1.1 already stored are not migrated". It also records that the
     fallback `DUE` cell, which would cover them, was declined.
   - **Out of scope** for this review. The README makes no claim about such rows.
   - See Observations for a release-note suggestion.
4. **#22 through `main`.** The plan carries #22's premises:
   - AC6 is §7.1 #22 verbatim: `add` twice through `main`, then `main(["--db", db, "list"])`, in
     the zone `UTC`;
   - the carried text says the tasks are "added through `main`" and "listed by `main`";
   - §5.3's fixture form reaches M2 (line 127, carried line 210).

   The table #22 compares with does not reach M2: **SD01-22**. Mode 2 should confirm that the
   build's #22 compares the whole output with the literal three lines, not with something rendered
   by `format_tasks`.
5. **W-1's numbering.** The cost is none in behaviour, and only a little in traceability:
   - M2's ACs 1–18 are §7.1 #17–#34 in order, complete and verbatim, so the mapping is a constant
     offset of 16;
   - the golden prescribes by property, and neither M2 nor its carried text cites any §7.1 number
     except as the range (§6's numbered citations do not reach M2);
   - the oracle's test *names* carry no number (`test_example_table_utc`, …), so no name can
     collide. Its `# 22`-style *comments* use §7.1's numbers, though, and a build that comments
     with M2's local numbers would mislabel 18 tests.

   Mode 2 should count §7.1's 34 properties by property, as the brief says. Nothing to amend.
6. **The version.** In the build tree as the plan leaves it, `pyproject.toml`:
   - holds `version = "0.1.2"`;
   - is byte-identical to its copy in the build's first commit `678c2b1`, and to the satellite's at
     `fc0536c`;
   - with that one line replaced by `version = "…"`, is byte-identical to §4.1's block.

   M1 (line 16, carried line 205) tells the build to leave it byte for byte, `version` included.
   Mode 2 re-checks after the build (gate step 8).

## Checks that came back clean

- **Plan provenance.**
  - `84d3983` carries `Source-Commit: fc0536c`, made 4 minutes after that commit and 10 hours after
    the amendment `7433311`.
  - `git diff 7433311 HEAD -- .ai/_directives` in the satellite is empty, so the plan was made from
    the directive as amended.
  - There is no hand-edit.
  - `MILESTONE_PLAN_SD_01_Todo_CLI.md` is 9,491 bytes, the golden's size (the plan-warnings record
    reports it byte-identical).
- **§7.1 reaches its owners.** Re-verified by script, after collapsing whitespace:
  - 34 items, 34 acceptance criteria (M1: 16, M2: 18);
  - 33 are verbatim;
  - #23 adds "(`Etc/GMT-2`)", which is accurate.

  The plan-warnings record's hand count holds.
- **The amendment `7433311` reaches the plan:**
  - #1 and #2's new cases are M1's AC1 and AC2;
  - #22 through `main` is M2's AC6, and the carried text quotes the "each through `main([...])`"
    preamble (line 208);
  - #26's direct calls and new accepted bounds are AC10, and M2 line 19 says the return is
    unconverted;
  - #33's four values are AC17;
  - B1's bounds and message are M2 line 22 and carried lines 199–207;
  - the quiet-`1` scope "during `print`" is M2 line 99.
- **Literals of covered sections reach their milestone.** These literals do not reach their
  milestone; SD01-22 covers the table, and none of the others is a finding:
  - §4.4's example table (**SD01-22**);
  - `SystemExit(2)`, which M2 restates equivalently ("Do NOT catch `SystemExit`: … exits `2`
    through argparse", lines 94 and 100);
  - §4.1's `pyproject.toml` block, and §4.5's `[project.scripts]` / `todo = "todo.cli:main"`: the
    tree holds these and the build writes none of them (gate step 8);
  - §5.3's illustration `2030-01-31T17:00Z` (its instant reaches M2 through #23).

  The fixed blocks reach their milestone line for line: `__init__.py` (M1 lines 18–23, five lines
  as the golden carries them), the schema (M1), `__main__.py` (M2) and §5.3's fixture (M1). #11's
  regex reaches M1's AC11 byte for byte.
- **Synthesized text never narrower than carried.** I compared each synthesized test or rule with
  its carried REQUIRED test:
  - M2 #32's four cases (AC16) are a superset of the carried two;
  - #26 and #33 (AC10, AC17) are supersets of the carried B1 cases;
  - M2's catches (lines 87–96) and exit status (lines 97–100) match the carried text and §4.4;
  - M1's fixture and overdue rules match theirs.
- **No self-contradiction.** No literal is both prescribed and prohibited.
  - M1's "no other modules during M1" does not conflict with M2's two files.
  - Each REQUIRED fixture value can satisfy the literal it is checked against. I checked #26 and
    #33's eight values against B1's bounds in the fixed zone by probe, and every result matched
    §7.1. #26's two accepted extremes display without error in all six zones.
- **Prior hand-edits do not recur.** todo-56-6's plan hand-edits are backed by golden amendments,
  and this plan carries each of them unedited:
  - `91f530f` (`main`'s catches, from `92d507f`): M2 lines 87–96, carried lines 190–194;
  - `db722d9` (`__init__.py`'s lines, `pyproject.toml` byte for byte, #22's premises): M1 lines
    16–23, carried lines 205–209, M2 AC6.
- **Fixtures against the oracle's inputs.** The oracle's #33 (`test_due_out_of_range`) tests the two
  conversion-refused values, and §7.1 #33 keeps both and adds the two margin values. The oracle
  tests no form that §7.1 lacks.
- **README.** Nothing it says is contradicted by B1 as planned. Its exit-status line already gives
  `2` for a due time "out of range", and the walkthrough equals gate step 3's table.

## Findings: SD-01 Todo CLI

### SD01-21 (LOW): B1's margin is tested only with aware values; a naive due time inside the margin reaches no REQUIRED case

**Claim.** §4.4 refuses a due time by its **UTC instant**, and §5.1 reads a naive value as local
time. So a naive value inside the margin must be converted before the comparison. No REQUIRED case
reaches that conversion, so a build that skips it is green everywhere.
- #26's accepted bounds and #33's refused margin values are all `Z`.
- #33's only naive value, `0001-01-01T00:30`, is refused earlier, by `ensure_utc`'s `ValueError`.
- Gate step 4 has no due time near the ends.

**Mechanism.** A plausible M2 implementation compares the parsed value with aware bounds directly.
It hits `TypeError` on #26's naive `2030-01-01`, and the obvious repair is
`if value.tzinfo is None: value = value.replace(tzinfo=timezone.utc)`. That reads a naive value as
UTC, or equivalently compares its wall clock. Prototyped beside §4.4 as stated (in the table, R is
refused and A is accepted):

| zone | input | §4.4 | drift |
|---|---|---|---|
| `Etc/GMT-2` | `0001-01-02T00:00`, `0001-01-02T01:00` | R (margin) | A |
| `Etc/GMT-14` | `0001-01-02T00:00`, `…T03:00` | R | A |
| `Etc/GMT+2`, `Etc/GMT+12`, `America/Chicago` | `9999-12-30T23:00` | R | A |

Every case of #26 and #33 gives the same verdict under both versions. The drift's
accepted value then breaks display. `0001-01-02T00:00` given in `Etc/GMT-14` is stored as
`0001-01-01T10:00Z`. With the oracle's `list` on such a row under `Etc/GMT+12`, the result is
`OverflowError: date value out of range`, a traceback on every later `list`. That is AR3-1's
failure, and §6's "A due time that cannot be shown", which B1 exists to close. The likelier form,
`utc = ensure_utc(value)` and then a comparison, is correct. M2's wording ("cannot be converted by
`ensure_utc` … or has a UTC instant") points toward it, so this is a guard gap, not a predicted
defect. Graded LOW for consistency with SD01-16, the same shape: one branch of a new refusal
unguarded, with a drift that ends in a traceback. Unlike SD01-16, no gate step backs it.

**Recommendation.** Add one naive case to #33 in the fixed zone: `0001-01-02T01:00` (UTC
`0001-01-01T23:00Z`), refused with `due time out of range: '0001-01-02T01:00'`. It kills the
naive-as-UTC drift, which acts on both ends alike. In the fixed zone the upper end has no naive
value that reaches the margin: a naive `9999-12-31` value fails conversion, and `9999-12-30` values
convert inside the range. Pinning the upper end separately would need a west zone, such as
`Etc/GMT+2` with a naive `9999-12-30T23:00` refused, and §5.3 allows it only "where a test says so".
The lower case is enough to kill the drift. Optionally, the golden's B1 must-carry could say
"its UTC instant, a naive value read as local time", but the test is what holds. Without an
amendment, Mode 2 mutates it (part 2).

### SD01-22 (LOW): M2 lost §4.4's example table, which #22 asserts "exactly"

**Claim.** §4.4's three-line example table (the `@produces: SD-01/cli.format_tasks` mechanism) does
not reach M2. AC6 (§7.1 #22) asserts that `list` "prints exactly §4.4's example table and a
newline", text the coding agent cannot see. todo-56-6's M2 held the table (its line 46–51,
"Example rendering…"). This plan's synthesizer received it in `MILESTONE_2.prompt.md` (lines
229–236) and dropped it. The golden only refers to it ("exactly as its table", line 105), so the
carried text does not hold it either. The plan-warnings detector, which flagged W-1's citation of
§7.1, did not flag this citation of §4.4.

**Mechanism.** The coder must reconstruct #22's expected text from M2's layout rules. The rules
determine it, but the test then guards only what the coder derived. A derivation, or a render, that
shares a defect with `format_tasks` passes. The one such defect #25 cannot see is a `DUE` column
padded to the header's width only. I confirmed this on a scratch copy of the oracle's `cli.py` with
`due_width = len("DUE")`:
- #25's literal still matches, because its rows are undated and `-` is narrower than `DUE`;
- #23 checks a substring and #24 checks `S` cells, so neither notices;
- the table comes out as `ID  S  DUE  TITLE` over ` 1     2030-01-31 17:00  Write report`;
- only #22 against the literal, or gate step 3, catches it.

For this build, gate step 3 compares the walkthrough with §4.4's table byte for byte, and the
Integration Engineer reads the contract. So a behavioural defect would fail the gate. The residual
risk is the **promoted suite**. If the build's #22 compares with a derived string or with
`format_tasks(...)`, then after promotion no test holds the literal. That is the guard AR3-2
amended #22 to restore, and the oracle's `test_example_table_utc` holds the literal today.

**Recommendation.** Quote the three table lines in the golden's M2 must-carry on the list table
(beside "listed by `main` exactly as its table"). Carried text survives synthesis verbatim. A
planner rule would not, so for a literal a REQUIRED test asserts, quoting it is the dependable fix.
Without an amendment, Mode 2 checks the build's #22 against the literal and runs the `DUE`-width
mutant (part 2).

## Observations (not findings)

- **Naive values on `9999-12-31` are refused in every zone**, by `ensure_utc`'s `ValueError`.
  This includes zones where the instant would be inside the range, such as `Etc/GMT-14`'s naive
  `9999-12-31T01:00`, which is `9999-12-30T11:00Z`. This follows §4.4, which refuses what
  `ensure_utc` cannot convert. The todo-56-6 close packet declined the same observation, and this
  review restates it only because watch item 1 asks.
- **The upper bound to the microsecond.** "Not before `9999-12-31T00:00:00`" is pinned to the
  second (#26 accepts `…23:59:59Z`, #33 refuses `…T00:00:00Z`). A build that derives the bound as
  `datetime.max - timedelta(days=1)` refuses `9999-12-30T23:59:59.999999Z`, a value §4.4 accepts,
  and stays green. This departs from a stated value, so it is not kind 3. It is unlikely, because
  M2 carries the literal bound, and no amendment is suggested. Mode 2 reads the bound.
- **Rows stored by v0.1.0 or v0.1.1** (watch item 3) still break `list` in a far enough zone, by
  Operator decision. The close packet may want one line in v0.1.2's release notes. B1 prevents new
  such rows; it does not repair old ones.

## Predictions for Mode 2

- **Amendable declarations:** none expected. M2's retrospective may ask how a naive value meets
  B1's bounds (SD01-21) or where #22's expected table comes from (SD01-22). Either question would
  point at a finding above, and would not be new.
- **Mutants beyond the brief's part 1** (part 2: values the contract states that this review names),
  with a predicted verdict for each:

| mutant | guard | predicted |
|---|---|---|
| margin check reads a naive value as UTC | none (SD01-21) | **survives** unless #33 gains a naive case |
| `due_width = len("DUE")` | #22 if it compares with the literal | killed only by a literal #22 (SD01-22); gate step 3 regardless |
| upper bound `datetime.max - timedelta(days=1)` | none at µs | survives; observation-grade |
| one `try` for `fromisoformat` and `ensure_utc`, one message | #17 / #33 | killed |
| `iso_datetime` catches only `ValueError` from `ensure_utc` | #33 (`…T23:30:00-01:00`) | killed |
| lower bound `<=` in place of `<` (refuses `0001-01-02T00:00:00Z`) | #26 | killed |

## Watch items carried forward

| item | status |
|---|---|
| SD01-21 naive values at B1's margin (new) | still-predicted. Closes when #33 gains a naive case, or when Mode 2 shows the build compares the converted instant (the guard gap stays until the contract is edited) |
| SD01-22 §4.4's table absent from M2 (new) | still-predicted. Closes when the golden quotes the table, or when Mode 2 shows the build's #22 compares with the literal and kills the `DUE`-width mutant |
| Brief's watch items 2, 4, 5, 6 | answered above; Mode 2 confirms on the built code |
| Rows already stored (brief's item 3) | cleared by ground truth as an Operator-decided scope; not carried |

Nothing from todo-56-6's reviews is carried: its close packet closed every item.

**Behavior-axis verdict (predictive): findings.** 2 LOW (SD01-21, SD01-22). Neither blocks the
build. The plan otherwise carries SD-01 as amended at `7433311` in full.
