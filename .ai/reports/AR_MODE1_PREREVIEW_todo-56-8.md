# Adversarial Review, Mode 1 (pre-build): todo-56-8

**Build:** `todo-56-8`, the fourth build of `todo` to run, to be released as v0.1.3. It implements
SD-01 Todo CLI as amended at `a3572ae` and `225cb3e`. It was planned at satellite commit `d5f22cf`
(plan commit `6065ccd`). There is no hand-edit, so the plan source is `d5f22cf`. 2 milestones.

**Read:**
- the brief `REVIEW_BRIEF_todo-56-8.md`;
- SD-01's front door, contract and golden, and the diffs of `a3572ae` and `225cb3e`;
- `PLAN_WARNINGS_todo-56-8.md`;
- `CLOSE_PACKET_todo-56-7.md`, `DECLARATIONS_todo-56-7.md` and `AR_MODE1_PREREVIEW_todo-56-7.md`;
- the build's `MILESTONE_1.md`, `MILESTONE_2.md`, `MILESTONE_PLAN_SD_01_Todo_CLI.md`,
  `.ai/synthesis/INDEX.md`, and the two milestone prompts (searched, not read whole);
- todo-56-7's as-built `MILESTONE_1.md` and `MILESTONE_2.md` (`.ai/reports/builds/todo-56-7/`),
  diffed against this plan's synthesized parts;
- the oracle (`todo-56-7`: this repository's `src/todo/cli.py`, `models.py`, `storage.py` and
  `tests/test_cli.py`);
- this repository's `README.md` and `hard-assets.toml`;
- the build tree's `pyproject.toml`, `README.md`, git log and `.ai/source_root`.

**Probes** ran host-direct with the build's `.venv/bin/python -I`, from the build root, with standard
input from `/dev/null`. The host's zone is CST (`-0600`); every probe that depends on the zone set
`TZ` explicitly. The scripts are in the session scratchpad:
- a script comparing §7.1's 34 items with the milestones' acceptance criteria after collapsing
  whitespace. It also checked each milestone's carried text against its golden bullet, the build's
  `pyproject.toml` against §4.1's block with the `version` line masked, and every backticked literal
  of §4.1–§4.5 against the covering milestone and its synthesis prompt;
- a prototype of §4.4's `iso_datetime` exactly as stated, beside three drifted variants: the old
  lower bound `0001-01-02`, a lower bound inside the last second (`1000-01-01T23:59:59.5Z`), and a
  naive value read as UTC. It ran over #26's and #33's values and four extra values, in six zones:
  `Etc/GMT-2`, `UTC`, `Etc/GMT+12`, `Etc/GMT-14`, `Asia/Manila` and `America/Juneau`. The last two
  have local-mean-time offsets of about ±15 h before the 19th century. Each zone also displayed the
  two extreme accepted instants;
- a byte comparison of AC6's fenced table, dedented, and of the carried string literal, with §4.4's
  example block.

Nothing in the build or in this repository was changed apart from this report.

## Summary

The plan carries SD-01 as amended. Both amendments reach it in full: C1's bound and its three new
values, and `a3572ae`'s one-line #20 and microsecond #26. §7.1's 34 tests are M1's and M2's
acceptance criteria: 30 are verbatim, and four are restated. **None of the four restatements narrows
what §7.1 asserts** (answered under the brief's plan warnings below). `pyproject.toml` holds `0.1.3`,
is byte-identical to the build's first commit, and matches §4.1 apart from that line.

There is one finding, LOW:

- **SD01-23:** C1's new lower bound is pinned only to the second. #26 accepts
  `1000-01-02T00:00:00Z` and #33 refuses `1000-01-01T23:59:59Z`. A build whose bound falls anywhere in
  the second between them passes every REQUIRED case and every gate step. One plausible form is
  "refuse up to and including `1000-01-01T23:59:59`". The upper bound has the same weakness, and it
  was closed at `a3572ae` (O3, P2-01). The lower bound did not get the same treatment when it moved.

**Behavior-axis verdict (predictive): findings.** 1 LOW (SD01-23), not blocking. A one-value
amendment to #33 closes it before the build. Otherwise it becomes a Mode 2 mutant.

## The plan's warnings: do the restated criteria narrow §7.1?

**No.** I re-ran the comparison by script. Its result matches the plan-warnings record: 30 verbatim
and four restated, as follows.

| § 7.1 | where | restatement | narrows? |
|---|---|---|---|
| #20 | M2 AC4 | moves "where `path` is the string given to `--db`" after the prefix, and says "contains" for "holds". It keeps "is one line ending in `\n`" | no. The carried golden text also says "on a standard error that is that one line" (M2 line 161) |
| #22 | M2 AC6 | "configured via the time zone fixture" for "set as §5.3 sets the fixed zone". Writes the table out in a fenced block indented inside the list item, followed by "a newline" | no. The block dedented is byte-identical to §4.4's. The carried literal (M2 line 205) plus `\n` is byte-identical too. Raw, with its indentation, it is not, so a test that copied the indentation would fail on a correct `format_tasks`. That failure corrects itself and cannot shelter a defect (watch item 4) |
| #23 | M2 AC7 | adds "(`Etc/GMT-2`)" | no. It is accurate (§5.3) |
| #26 | M2 AC10 | "a datetime" for "a value", twice | no. If anything it is stricter about the type, and `iso_datetime` returns a `datetime` in any case |

The fixture wording in #22 points at the only fixture M2 shows, which is hard-wired to `Etc/GMT-2`.
AC6 opens with "In the zone `UTC`", and a `UTC` fixture in the oracle's form is the obvious reading.
A build that ran #22 in `Etc/GMT-2` would fail against the literal, not pass.

W-1 (M1's "§7.1 #1–#16" lead-in) costs nothing. M1's local numbers 1–16 are §7.1's #1–#16, so no
number can be mislabelled. **Concur with the disposition.**

## Answers to the brief's watch items

1. **C1's bound.** §4.4, and M2 (line 24 and carried lines 182–196), compare **the UTC instant
   `ensure_utc` returns** with `1000-01-02T00:00:00+00:00` ("before" refuses) and
   `9999-12-31T00:00:00+00:00` ("not before" refuses). M1 line 35 makes `ensure_utc` read a naive
   value as local time through `value.astimezone()`. In `Etc/GMT-2`, by probe with §4.4 as stated:
   - #33's naive `1000-01-02T01:00` becomes `1000-01-01T23:00Z` and is **refused** by the margin,
     as #33 requires. A naive value read as UTC would accept it, and so would the old bound. #33
     kills both drifts;
   - #33's `1000-01-01T23:59:59Z` is refused, and #26's `1000-01-02T00:00:00Z` is accepted.
   - **The lowest accepted instant shown in the far western zones** keeps a four-digit year:
     `1000-01-02T00:00Z` shows as `1000-01-01 12:00` in `Etc/GMT+12`. It shows as `1000-01-01 08:03`
     in `Asia/Manila`, whose pre-1845 local mean time is `-15:56:08`, one of the largest offsets in the
     tz database. The highest accepted instant, `9999-12-30T23:59:59.999999Z`, shows as
     `9999-12-31 13:59` in `Etc/GMT-14`.
   - Python bounds `utcoffset()` strictly inside ±24 h, so the margin of one day at each end keeps
     four digits in every zone, as §4.4's new sentence claims. **Clean as planned.**
2. **Platform independence.** This is Mode 2's to probe (no code exists yet). Two facts for it:
   - On this host, `datetime(999, 6, 1, tzinfo=utc).strftime("%Y-…")` gives `0999-06-01…`. The host
     pads, as the brief says, so the old-bound mutant here fails only #33's two new values. It does
     not fail #26, because the old bound also accepts `1000-01-02T00:00:00Z`.
   - **The oracle's suite is blind to C1.** Its #33 values sit at year 1, so both bounds refuse
     them, and its #26 fails on the unmutated build (the expected failure). No oracle test can kill
     a C1 mutant, so the differential is uninformative there, and the build's #26 and #33 are C1's
     only guards.

   The "Event loop is closed" warning can only be seen when code runs: carried to Mode 2.
3. **#20's one line.** M2 AC4 and the carried text both state the one-line predicate. A test that
   asserts only `endswith("\n")` and the prefix would survive W-10, so Mode 2 must read the
   assertion. **Note for Mode 2:** the oracle's `test_20_unusable_database` asserts only the prefix
   and the absence of `Traceback`, not the line count. So W-10 is guarded by the build's #20 and gate
   step 4 alone, and the oracle's suite cannot kill it.
4. **#22's indented table.** See the table above. The dedented block and the carried string literal
   are each byte-identical to §4.4. Mode 2 checks that the build's #22 compares the whole output
   with the unindented three lines plus `\n`. It also re-runs the `DUE`-width mutant
   (todo-56-7's P1-13).
5. **The version.** In the build tree as the plan leaves it, `pyproject.toml`:
   - holds `version = "0.1.3"`;
   - is byte-identical to its copy in the build's first commit `96a07a4`, and to this repository's
     at `d5f22cf`;
   - with that line masked as `version = "…"`, is byte-identical to §4.1's block.

   M1 (line 16, carried lines 196–197) leaves it byte for byte. Mode 2 re-checks it at gate step 8.

## Checks that came back clean

- **Plan provenance.** `6065ccd` carries `Source-Commit: d5f22cf…`. It was made at 12:21, three
  minutes after `d5f22cf` (12:18) and seven after `225cb3e` (12:14). `git diff 225cb3e HEAD --
  .ai/_directives` is empty. `225cb3e..d5f22cf` touches only `pyproject.toml` and
  `scaffold/todo/pyproject.toml`. `MILESTONE_PLAN_SD_01_Todo_CLI.md` is byte-identical to the golden
  (`cmp`).
- **Carried text.** Each milestone's `## Carried from the directive` section holds its golden bullet
  verbatim (script).
- **§7.1 reaches its owners.** There are 34 items and 34 acceptance criteria (M1 16, M2 18) in order.
  #11's regex reaches M1 AC11 byte for byte.
- **Literals reach their milestone and prompt.** All 163 backticked literals of §4.1–§4.5 are in
  the synthesis prompt of the milestone that covers them. Twelve are not in the milestone as
  written, and each one is restated equivalently:
  - the table-escaped `\|` forms (`datetime | None`, `-> Task | None`, the method signatures) appear
    unescaped (M1 lines 41, 79–90);
  - `TaskStore.db` appears as "`db` (property)";
  - `Task.is_overdue()` appears as `task.is_overdue()`;
  - `format_tasks(await store.list(overdue=args.overdue))` is split into two steps (M2 line 62);
  - `parser.parse_args(argv)` is left implicit in the signature;
  - `SystemExit(2)` appears as "exit code `2` through argparse";
  - `[project.scripts]` / `todo = "todo.cli:main"` are in the tree, and the build writes neither.

  These are the same absences todo-56-7's pre-review cleared, minus the example table, which the
  golden now quotes.
- **Synthesized text never narrower than carried.**
  - M2 AC10 and AC17 hold every value of the carried C1 must-carry.
  - M2 `run` (lines 63–64) restates the id range as `args.id < -2**63 or args.id > 2**63 - 1`,
    which is the carried range.
  - M2 `main` (lines 69–76) matches the carried catches.
  - Unlike todo-56-7's M2, this M2 has no exit-status block. Each status still follows from a rule
    M2 states: `main`'s returns, argparse's `SystemExit`, and `iso_datetime`'s two
    `ArgumentTypeError`s. Nothing is lost.
- **No synthesized addition beyond the contract.** The diff of both synthesized parts against
  todo-56-7's is rewording and reordering. There is one new pin, M1's
  `datetime.now(timezone.utc)` for "the current UTC time", which is the same value.
- **No self-contradiction.**
  - M1's "no additional modules during this milestone" does not conflict with M2's two files.
  - Every value of #26 and #33 meets the bound it is checked against, by probe in `Etc/GMT-2`.
  - #26's extremes display without error in all six zones.
- **Fixtures against the oracle's inputs.** The oracle's #26 and #33 test no form §7.1 lacks.
  §7.1 moves their year-1 margin values to year 1000 and adds `9999-12-30T23:59:59.999999Z`.
- **README.** The build's `README.md` is the scaffold's placeholder. `hard-assets.toml` carries the
  repository's copy, so promotion keeps it. The repository README says `2` covers a due time "out of
  range". It states no range and gives no example before 1000, so C1 contradicts nothing in it.
- **Hand-edits.** There are none in this plan or in todo-56-7's, so none can recur.

## Findings: SD-01 Todo CLI

### SD01-23 (LOW): C1's lower bound is pinned to the second, not the microsecond

**Claim.** §4.4 refuses a UTC instant "before `1000-01-02T00:00:00+00:00`". The REQUIRED cases on
either side of it are a whole second apart:
- #26 accepts `1000-01-02T00:00:00Z`;
- #33 refuses `1000-01-01T23:59:59Z`, and the naive `1000-01-02T01:00` (`23:00Z`).

Any bound `B` with `1000-01-01T23:59:59Z < B ≤ 1000-01-02T00:00:00Z` passes all three. The upper
bound had the same gap until `a3572ae` added `9999-12-30T23:59:59.999999Z` to #26 (O3). That
amendment came from todo-56-7's P2-01 mutant, which survived. `225cb3e` moved the lower bound, but
the #33 value it added sits one second short of the bound, not one microsecond.

**Mechanism.** A build that writes the refused range as inclusive of its last whole second:
`if instant <= datetime(1000, 1, 1, 23, 59, 59, tzinfo=timezone.utc)`. Or one that derives the bound
by truncation, as `datetime(1000, 1, 1, 23, 59, 59, 500000, …)`. By probe, the second form gives the
same verdict as §4.4 on every value of #26 and #33 in all six zones. It accepts
`1000-01-01T23:59:59.999999Z`, which §4.4 refuses. The accepted value keeps a four-digit year in
every zone (`1000-01-01 11:59` in `Etc/GMT+12`), so C1's platform property survives. The defect is
a departure from a value the contract states, so it is not kind 3. There is no gate step near either
bound. The oracle's suite cannot see it either (watch item 2), so after promotion nothing guards the
lower bound's last second.

**Recommendation.** Add `1000-01-01T23:59:59.999999Z` to #33's refused values, and to the golden's
C1 must-carry beside `1000-01-01T23:59:59Z`. This mirrors O3. Without an amendment, Mode 2 mutates it
(part 2, below).

## Observations (not findings)

- **§6's "on any platform" is wider than any guard can check, and wider than C1 makes true.**
  - C1 makes `%Y` platform-independent for every value `iso_datetime` accepts, and no other path
    puts a due time below year 1000 into the store.
  - `TaskStore.add` itself has no bound, but its only caller is `run`, behind `iso_datetime`.
    Graded against every caller (§Ground-Truth Discipline 5), it is not a finding.
  - Displaying any due time before 1970 goes through `time.localtime` with a negative timestamp
    (`_pydatetime.datetime._local_timezone`, read on this host's Python 3.15). On Windows, CPython's
    `localtime` refuses negative timestamps. I did not verify this on Windows: I infer it from the
    code path and from the documented limits of `localtime` on Windows.
  - If it holds, `list` over an accepted `1000-…` due time fails on Windows, and §6 overclaims.
  - `pyproject.toml` declares no platform, and the Operator declined a Linux gate step.

  **Suggestion:** §6 could name its platforms (for example, Linux and macOS) instead of "any".
  Nothing to amend for this build.
- **The oracle cannot guard either `a3572ae` amendment.** Its #20 does not count lines, and its #26
  lacks the microsecond value. The promotion of this build therefore **gains** these guards: the
  differential will show no lost guard there, and that is the expected result, not a finding.

## Predictions for Mode 2

- **Amendable declarations:** none expected. The retrospectives may mention one of these:
  - #22's indented table;
  - that `strftime("%Y")` platform behaviour is invisible on the host.

  Neither would be new.
- **Mutants** (part 1 is the brief's; part 2 is the values this review names), each with its
  predicted verdict. Record `TZ` beside each, as the brief asks.

| part | mutant | guard | predicted |
|---|---|---|---|
| 1 (`225cb3e`) | lower bound back to `0001-01-02T00:00:00Z` | #33 `1000-01-01T23:59:59Z`, `1000-01-02T01:00` | killed by the build's suite only |
| 1 (`a3572ae`, AR4-1) | W-10: a second standard-error line on the database error | #20 if it counts lines; gate step 4 | killed only if #20 asserts the count or equality with one line |
| 1 (`a3572ae`, O3) | upper bound one microsecond early (P2-01) | #26 `9999-12-30T23:59:59.999999Z` | killed |
| 2 (SD01-23) | lower bound `<= 1000-01-01T23:59:59Z` (or `B = …23:59:59.5Z`) | none at µs | **survives** unless #33 gains `1000-01-01T23:59:59.999999Z` |
| 2 | margin compares a naive value as UTC | #33 `1000-01-02T01:00` | killed |
| 2 | lower bound `<=` in place of `<` at `1000-01-02T00:00:00Z` | #26 | killed |
| 2 | `due_width = len("DUE")` | #22 against the literal | killed if #22 compares with the unindented literal |

- **Probe** (watch item 2, optional): run the build's suite once in `python:3.11-slim`, and examine
  the "Event loop is closed" warning if it appears.

## Watch items carried forward

| item | status |
|---|---|
| SD01-23 lower bound to the second (new) | still-predicted. Closes when #33 gains `1000-01-01T23:59:59.999999Z`. Until then, Mode 2 runs the mutant |
| AR4-1 (#20 one line), amended at `a3572ae` | cleared at the contract layer: carried into M2 AC4 and the golden's text. Mode 2 proves the guard by W-10 (part 1) |
| O3 (upper bound to the µs), amended at `a3572ae` | cleared at the contract layer: in M2 AC10 and the carried text. Mode 2 proves it by P2-01 (part 1) |
| C1 (`225cb3e`) | carried to M2 in full. Mode 2 proves it by the old-bound mutant (part 1) and the Linux probe |
| Brief's watch items 3, 4, 5 | answered above. Mode 2 confirms them on the built code and the gate |

Nothing else from todo-56-7 is carried: its close packet closed every item.

**Behavior-axis verdict (predictive): findings.** 1 LOW (SD01-23), not blocking. Otherwise the
plan carries SD-01 as amended at `a3572ae` and `225cb3e` in full.
