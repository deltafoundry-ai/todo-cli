# Adversarial Review, Mode 1 (pre-build): todo-56-5

**Build:** `todo-56-5`, the first build of the `todo` satellite that will run. Planned from SD-01
Todo CLI as amended at `ca71577`, at satellite commit `3e3d1b6` (build plan commit `bcf1af5`).
2 milestones.
**Read:** the brief `REVIEW_BRIEF_todo-56-5.md`; SD-01's front door, contract, golden and
`.architect.md`; `PLAN_WARNINGS_todo-56-5.md`; `AR_MODE1_PREREVIEW_todo-56-4.md` and
`CLOSE_PACKET_todo-56-4.md`; the build's `MILESTONE_1.md`, `MILESTONE_2.md`,
`MILESTONE_PLAN_SD_01_Todo_CLI.md` and `.ai/synthesis/INDEX.md`; the build's coding persona; the
oracle `v0-one-shot` (`src/`, `tests/`); the satellite `README.md`.
**Probes** ran host-direct with the build's `.venv/bin/python` and `.venv/bin/pytest` (Python
3.15.2), on a host whose zone is CST (`-0600`). Scratch files only; nothing in the build or the
satellite was changed apart from this report.
**Reviewed:** 2026-12-15.

## Summary

The amendment at `ca71577` holds. Every finding of the todo-56-4 pre-review is now a contract edit,
and each edit reaches the milestone that owns it, verbatim. All 31 REQUIRED tests reach their
owners, and all five literal blocks reach theirs byte for byte.

What is left is smaller and of two kinds:
- **Values the contract states that a REQUIRED test checks only in part.** Three are `@produces`
  literals checked only by prefix or by presence: the `--due` error's example, the database error's
  `{args.db!r}: {exc}`, and the parser's `prog` and metavars. The last is the part of SD01-10 the
  amendment did not cover. A build that paraphrases any of them is green everywhere.
- **Test mechanics the planner dropped or narrowed.** M2 cites §5.3 for how to fix the zone but
  does not hold it. M1 holds a narrowed form. Ground truth on this host shows neither can change
  this build's result. They are portability risks for a Linux run.

None of the findings blocks the build. All are LOW.

**Behavior-axis verdict (predictive): findings.** 5 LOW against SD-01, all candidate amendments.
No MED.

## Checks that came back clean

Each was verified against the files, not taken from a report.

- **Plan provenance.** SD-01 last changed at `ca71577` (12:12:42). The plan's `Source-Commit` is
  `3e3d1b6` (12:12:47), and `git log 3e3d1b6..HEAD -- .ai/_directives` is empty. The synthesis
  files are from 12:22. The satellite worktree is clean. So the plan reads the amended directive,
  and no amendment postdates it.
- **The plan file.** `MILESTONE_PLAN_SD_01_Todo_CLI.md` is byte-identical to
  `SD_01_Todo_CLI.golden.md` (`cmp`).
- **REQUIRED-test arity.** §7.1 has 31 items. M1's acceptance criteria hold #1–#16 under the same
  numbers. M2's hold #17–#31, renumbered AC 1–15 (AC *k* is §7.1 #(16+*k*)). Text-compared item by
  item, all 31 are verbatim except two insertions: M1 AC 1 and M2 AC 7 add "(`Etc/GMT-2`)" after
  "In the fixed zone". Both are faithful to §5.3 and help.
- **Golden REQUIRED tests.** Each "REQUIRED test, by property" in the golden is present in its
  owner's acceptance criteria. M1 has #10, #11, #1/#9, #4, #13, #3, #5, #6 and #16. M2 has #19, #30,
  #22, #23, #24, #25, #31, #28 and #29. The golden names no test, so the dropped-must-carry detector
  is blind here, as the plan-warnings record says. This hand count stands in for it.
- **Literal blocks.** Each fenced literal was extracted, dedented and byte-compared. Five of five
  are IDENTICAL: `pyproject.toml`, `__init__.py`, the schema, the §4.4 example table and
  `__main__.py`.
- **Other pinned literals.**
  - The one regex the contract pins (#11's `created_at` pattern) reaches M1 AC 11 byte for byte.
  - These reach M2 verbatim (lines 18, 26, 31–34 and 60–72): the `iso_datetime` message, the
    `--db` help, the four subcommand helps, the three argument helps, the error lines and the
    `run` table.
- **Enumerations.**

  | item | contract | milestone |
  |---|---|---|
  | `Task` fields | 5 | M1: 5 |
  | `TaskStore` methods | 5 | M1: 5 |
  | subcommand table | 4 rows | M2: 4 |
  | `run` table | 4 rows | M2: 4 |
  | `main` catches | 2 | M2: 2 |
  | §6 anti-patterns | 9 | 5 to M1 (blank title, row for an invalid task, reused id, stored form, store after close); 5 to M2 (blank title, `SystemExit`, traceback, other exception, extra module) |

- **Self-contradiction scan.**
  - **#16's three cases.** They agree with M1 lines 116–118 (§4.3's "clears it on every exit
    path").
  - **#30's patch target.** `TaskStore.list` is patched on the class, so the patch reaches `cli`
    however `cli` imports `TaskStore`.
  - **#31 under `COLUMNS=200`.** v0's parser, run on this venv's Python 3.15.2, puts every §4.4
    help string on one unwrapped line of the three `--help` outputs. So #31 is satisfiable as
    written.
  - **Literals that must not appear.** No milestone prescribes and prohibits the same literal.
- **The build tree's starting state.**
  - `pyproject.toml` equals §4.1 and the scaffold's copy.
  - `src/` holds only `.gitkeep` and the egg-info.
  - The build's coding persona is byte-identical to the satellite's.
- **Persona agreement.**
  - The persona's `default_factory` example still names `created_at`. M1 line 81 and AC 4 now
    state "no default" and test it, so the habit is caught (SD01-7).
  - The persona's "do NOT assert a closed set" rule agrees with §7.2 step 7 owning the module list.
- **Global-section bleed.** None. Each non-global section (§4.1–§4.5) is claimed by exactly one
  milestone. §7.2 is the gate.
- **The README (R-1).** Lines 12 and 73 now read `pip install -e '.[dev]'`, and lines 57 and 65
  state the blank-title rule (`3dc3a00`).
- **W-1 from the plan-warnings record.** Confirmed:
  - M1 line 58 cites "the five defined in Contract §2" and names none of them.
  - M1's carried text names three modules and never `cli.py` or `__main__.py`.
  - M2 line 99 and its carried must-carry (line 163) name all five.

  I agree with the disposition and the watch item. SD01-12 below is another citation of the same
  class that the detector did not report.

## Findings: SD-01 Todo CLI

### SD01-11 (LOW): Two `@produces` error texts are checked only by their prefix

**Claim.** §4.4 states two error texts by value, and each carries a `@produces` tag:
- `SD-01/cli.iso_datetime`: `invalid ISO-8601 datetime: {text!r} (example: 2030-01-31T17:00 or 2030-01-31T17:00:00+02:00)`.
- `SD-01/cli.main_db_error`: `todo: error: cannot use database {args.db!r}: {exc}`.

No REQUIRED test and no gate step checks either one past its prefix.

**Mechanism.**
- **The `--due` message.** #17 (M2 AC 1) and gate step 4 assert only that standard error
  *contains* `invalid ISO-8601 datetime: 'next tuesday'` (or `'tomorrow'`). The parenthesised
  example is never read. A build that drops it, or rewrites it to say `YYYY-MM-DD`, passes
  everything.
- **The database error.** #20 (M2 AC 4) and gate step 4 assert only `startswith("todo: error:
  cannot use database ")` and the absence of `Traceback`. A build that prints `{args.db}` without
  `!r`, or drops `: {exc}`, passes everything.
- **The anchor record will still say CARRIED.** Both literals are present in M2, so
  `deltactl eval anchors` will score them CARRIED. Presence in the milestone is not a guard.

**Contradiction-in-practice.** The golden's M2 must-carry (M2 line 142) says the three error lines
are "asserted by equality", and it includes the database line. AC 4, from §7.1 #20, says
"starts with". The carried text governs, and the persona's rule also says to assert an error line
by equality. So this build will probably pin the line by equality, hard-coding SQLite's
`unable to open database file`. A rebuild that follows AC 4 will not. The guard is the coder's
habit, not the contract's.

**Recommendation.**
- **#17:** assert the whole argparse message tail, ending
  `invalid ISO-8601 datetime: 'next tuesday' (example: 2030-01-31T17:00 or 2030-01-31T17:00:00+02:00)\n`.
- **#20:** assert that standard error starts with `f"todo: error: cannot use database {db!r}: "`,
  where `db` is the path the test passed. That pins the `!r` and the separator without pinning
  SQLite's wording.
- **The golden's M2 line:** say "by equality" only for the two lines with no `{exc}`.

**Ring:** isolation.

### SD01-10 (residual, LOW): `prog` and the three metavars are still unchecked

**Claim.** The todo-56-4 pre-review listed these contract-stated parser values:
- `prog="todo"`;
- `description`;
- `metavar` `PATH`, `COMMAND` and `DATETIME`;
- the help strings.

The amendment's #31 pins `description` and the help strings. It does not pin `prog` or any metavar.

**Mechanism.**
- #31 asserts that each help string is present in the `--help` output. It does not read the usage
  line or the option column.
- **Ground truth.** v0's parser under `COLUMNS=200` prints `usage: todo [-h] [--db PATH] COMMAND ...`
  and `--due DATETIME`.
- **Dropping the metavars.** A build that drops `metavar=` shows `--db DB`, `{add,list,done,rm}`
  and `--due DUE`, and still passes #31.
- **Dropping `prog`.** A build that drops `prog="todo"` gets argparse's default program name from
  `sys.argv[0]`. Through the console script that is still `todo`, so gate steps 3 and 4 cannot
  see it. Under `python -m todo` and in tests it differs, and no check reads it there.
- **Grading.** These are values the contract states, so a departure is not kind 3.

**Recommendation.** Extend #31: the `--help` output contains `usage: todo `, `--db PATH` and
`COMMAND`, and the `add --help` output contains `--due DATETIME`.

**Ring:** isolation.

### SD01-12 (LOW): M2 cites §5.3 for the zone mechanism but does not hold it; M1 holds it narrowed

**Claim.** §5.3 says how a test fixes the zone. It sets `TZ` with `monkeypatch.setenv` and calls
`time.tzset()`. On teardown it removes the override and *then* calls `time.tzset()`.

**Mechanism.**
- **M2 does not hold the mechanism.** M2 AC 6 (#22) says "In the zone `UTC` (set as §5.3 sets the
  fixed zone)". M2 never states the mechanism: `tzset`, `monkeypatch.setenv` and `TZ` appear
  nowhere in `MILESTONE_2.md`. §5.3 is in M2's prompt slice (`INDEX.md`: sections 5.1–5.3), so the
  synthesis dropped it. The detector reported W-1 for M1's §2 citation but not this one
  (`PLAN_WARNINGS_todo-56-5.md` records one warning).
- **M1 holds a narrowed form.** M1 line 148 says "restoring it on teardown with `time.tzset()`",
  without §5.3's order: remove the override, then call `tzset`. The carried must-carry (M1 line
  196) points to "Contract §5.3", which M1's coder cannot read.
- **The trap in the narrowed form.** Its natural reading is a fixture that does
  `monkeypatch.setenv(...); time.tzset(); yield; time.tzset()`. That fixture tears down before
  `monkeypatch` undoes `TZ`, so its `tzset()` re-reads the fixed zone.
- **Ground truth on this host** (scratch probe, macOS, the build's pytest):
  - Setting `TZ` *without* `tzset()` already changes `astimezone()` (`-06:00` → `+02:00`).
  - After that natural fixture tears down, the offset is back to `-06:00`, with `TZ` unset.

  So macOS's libc re-reads `TZ` on each conversion. Neither omission can change this build's
  results.
- **On glibc** (Linux, CI), both bite.
  - A test that omits `tzset()` keeps the host zone. #22 and #23 would then fail loudly.
  - The natural fixture leaks the fixed zone into every later test, and that is silent. The suite
    runs `test_cli.py` before `test_models.py` and `test_storage.py`, so a leaked `UTC` would make
    SD01-13's default-`now` guards vacuous.

**Recommendation.**
- Restate §5.3's mechanism, with its teardown order, in the golden's M2 must-carry, as M1's must-carry
  already states the zone.
- In §5.3, make the order explicit, for example "`monkeypatch.undo()` (or `delenv`), then
  `time.tzset()`". Or prescribe `with monkeypatch.context() as m:` around the zone-dependent body,
  with `time.tzset()` after the block.
- With the close packet's W-1 amendment (§6 naming the five modules), this is the second citation
  the planner drew by reference. Consider having §5.3 and §6 state their content where they are
  cited.

**Ring:** isolation.

### SD01-13 (LOW): The default-`now` guards bite only on a host that is not UTC

**Claim.** SD01-5's amendment put #1 and #9 in the fixed zone, but not #13 (the default `now` of
`list(overdue=True)`) or #2 (the default `now` of `is_overdue`). Neither depends on the zone for a
*correct* build, so §5.3's rule ("a test that depends on the local time zone fixes it") does not
make the coder fix it.

**Mechanism.** Consider a default `now` taken as naive local wall time and stored or compared as if
it were UTC: `datetime.now()` formatted with a literal `+00:00`, or `datetime.utcnow()` passed
through `ensure_utc`. The error is the host's offset.
- On this CST host, #13 (±1 min / +1 h) and #2 (±1 h) kill it.
- On a UTC host they cannot. There the mutant and the correct code agree.

So the guard depends on where the suite runs. A rebuild verified on a UTC machine proves nothing
about it.

**Recommendation.** State #13 and #2 "in the fixed zone". `Etc/GMT-2` is 2 h from UTC, which is
more than both margins, so both mutant forms are killed on any host.

**Ring:** isolation.

### SD01-14 (LOW): Files the contract gives exactly, and a line it prescribes, that no check reads

**Claim.** The contract gives these by value, and no REQUIRED test or gate step compares them:
- `pyproject.toml` (§4.1, "exactly this");
- the docstring of `src/todo/__init__.py` (§4.1, "exactly this"). Gate step 6 checks only that
  `__version__` equals the metadata version;
- `cli.py`'s closing `if __name__ == "__main__": sys.exit(main())` (§4.5).

**Mechanism.**
- **`pyproject.toml`.** The tree already holds §4.1's `pyproject.toml`, and M1 line 16 says to
  maintain it, so this build is unlikely to touch it. But a build that edits it passes every check,
  for example by dropping `addopts = "--timeout=20"` or adding a dependency. Gate step 1 still
  passes without `--timeout`.
- **The `__main__` guard.** A `cli.py` without it passes everything: `python -m todo` goes through
  `__main__.py`, and nothing runs `python -m todo.cli`. Without the guard, `python -m todo.cli`
  exits `0` and does nothing.

**Recommendation.**
- Add a gate step that compares `pyproject.toml` and `src/todo/__init__.py` with §4.1's blocks, byte
  for byte. Both are fixed text, so this costs nothing.
- For the guard: either a §7.1 test that `python -m todo.cli --db <tmp> add hi` prints
  `Added task 1: hi`, or drop the guard from §4.5 if no caller needs it.

**Ring:** isolation.

## Predictions for Mode 2

**Amendable declarations** I expect the retrospectives to raise:
- **M2: the zone mechanism.** M2 references §5.3 without holding it (SD01-12). I expect the coder
  to re-derive the mechanism, or to reuse M1's fixture from the tree, and possibly to declare the
  gap.
- **M1: §2's list.** M1 cites §2's module list without holding it (W-1). This is likely declared
  as a spec gap.
- **Where the fixed-zone fixture lives.** Three test files need it. A `tests/conftest.py` is likely.
  §2's "Test files the build writes" lists three and neither allows nor forbids a fourth, so it is
  a silence for the Project Architect to settle: should §2's list be closed?
- **The database error's equality assertion** (SD01-11). This means the hard-coded SQLite message,
  `unable to open database file`.

**The interior row.** Do not report a divergence in the placeholder `id` that `add` uses to build
its validating `Task`. The todo-56-4 close packet declined it as interior; v0 uses `0`.

**Guards Mode 2 should mutate** (part 2). The amended tests should now kill the todo-56-4
predictions, and each kill is the proof that closes its watch item.

| guard | mutant | prediction |
|---|---|---|
| stored form (SD01-3) | `_to_db` → `ensure_utc(v).isoformat()` | killed by #11 |
| `!` marker (SD01-2) | `"!"` → `" "` | killed by #24 |
| `DUE` local time (SD01-1) | drop `.astimezone()` in `DUE` | killed by #23 |
| widths (SD01-6) | `ID` width fixed at 2; `DUE` width fixed at 16 | killed by #25 |
| lifecycle (SD01-4) | leave `_db` set after close; close only when `exc_type is None` | killed by #16 |
| `created_at` (SD01-7) | `Field(default_factory=…)` on `created_at` | killed by #4 |
| catch-all (SD01-8) | `except Exception` in `main` printing `todo: error:` | killed by #30 |
| module list (SD01-9) | add `src/todo/fmt.py` | killed by gate step 7 only |
| help strings (SD01-10) | paraphrase one help string | killed by #31 |
| `ensure_utc` (SD01-5) | naive → UTC | killed by #1 and #9 in the fixed zone, on any host |
| default `now` (SD01-13) | `list`: naive local `now` with literal `+00:00`; `is_overdue`: `utcnow()` | killed on this CST host only; record the zone |
| `--due` example (SD01-11) | drop the `(example: …)` suffix | survives |
| database error (SD01-11) | `{args.db}` without `!r` | survives #20; killed only if the build asserts by equality |
| `prog` / metavars (SD01-10) | drop `prog=` or `metavar=` | survives |
| `__main__` guard (SD01-14) | delete the guard from `cli.py` | survives |
| strict `<` | `due_at <= ?` in SQL, `<=` in `is_overdue` | survives (no test puts a due time exactly at `now`) |
| `now` to UTC | `list` formats `now` without `ensure_utc` | survives unless #10's `base` is not UTC |
| `OSError` | drop `OSError` from `main`'s `except` | survives (#20 raises `sqlite3.OperationalError`) |
| overdue tie-break | `ORDER BY due_at` without `id` | survives (#12 has no tie among overdue tasks) |
| sanity | title validator → v0's `Field(min_length=1)` | killed by #3, #5, #19 |
| sanity | `main` catching `SystemExit` | killed by #17, #27 |

The `strict <`, `now to UTC`, `OSError` and tie-break rows are values the contract states that no
caller outside the tests exercises. I report them as mutation predictions, not as findings. Mode 2
grades each one against its readers.

**Not read by any check.** No gate step reads `pyproject.toml` (SD01-14). Mode 2 should diff it
against §4.1 by reading it.

**The oracle's suite.** v0's `tests/test_cli.py` (10 test functions, 11 cases with the `done`/`rm`
parametrization) and `tests/test_storage.py` (11 tests) call only `main`, `Task` and `TaskStore`. No test imports `build_parser` (D1), and none passes a
blank title expecting it to be accepted (D3). I expect them to pass in full on a correct build.
Grade any failure as a finding before tracing it to D1–D6.

## Watch items carried forward

Each todo-56-4 item was closed by a contract edit at `ca71577`. Mode 2 confirms that the edit holds
in the build, with the mutant named in the table above. An item whose mutant is killed is reported
once more in Mode 2 as closed, then retired.

| item | status |
|---|---|
| SD01-1 `DUE` local time | contract edited (§5.3, #23); reaches M2 AC 7; awaiting mutant proof |
| SD01-2 `!` marker | contract edited (#24); reaches M2 AC 8; awaiting mutant proof |
| SD01-3 stored text format; §6's carrier | contract edited (#11, §6, `.architect.md` reason); reaches M1 AC 11 and line 110; awaiting mutant proof |
| SD01-4 `TaskStore` lifecycle | contract edited (§4.3, #16); reaches M1 lines 116–118 and AC 16; awaiting mutant proof |
| SD01-5 zone-dependent guards; default `now` | contract edited (#1, #9, #13); **partly open**: #13 and #2 are host-dependent (SD01-13) |
| SD01-6 width rules | contract edited (#25); reaches M2 AC 9; awaiting mutant proof |
| SD01-7 `created_at` default | contract edited (#4); reaches M1 line 81 and AC 4; the persona example is unchanged (declined); awaiting mutant proof |
| SD01-8 traceback-rule scope | contract edited (§6, #30); reaches M2 line 72 and AC 14; awaiting mutant proof |
| SD01-9 no other modules | contract edited (golden M2, §7.2 step 7); reaches M2 line 99; awaiting gate step 7 |
| SD01-10 parser display literals | contract edited (#31, help strings); **partly open**: `prog` and metavars (SD01-10 residual) |
| R-1 README extra | cleared by ground truth: README lines 12 and 73 read `.[dev]`; not carried further |
| W-1 (plan warnings) M1's §2 citation | still-predicted; Mode 2 checks that M1's tests hold no closed-set check of `src/todo/` |
| SD01-11 to SD01-14 (new) | still-predicted |

**Behavior-axis verdict (predictive): findings.** 5 LOW, all candidate amendments, none blocking.
