# Adversarial Review, Mode 1 (pre-build): todo-56-4

**Build:** `todo-56-4`, the first build of the `todo` satellite. Planned from SD-01 Todo CLI at
satellite commit `eeed449` (build plan commit `d6aecb6`). 2 milestones.
**Read:** the brief `REVIEW_BRIEF_todo-56-4.md`; SD-01's front door, contract, golden and
`.architect.md`; `PLAN_WARNINGS_todo-56-4.md`; the build's `MILESTONE_1.md`, `MILESTONE_2.md`,
`MILESTONE_PLAN_SD_01_Todo_CLI.md`, `.ai/synthesis/`; the build's coding persona; the oracle
`v0-one-shot` (`src/`, `tests/`, `README.md`); `hard-assets.toml`.
**Reviewed:** 2026-12-15.

## Summary

The plan is a faithful carry of the contract. Every literal block, enumeration and REQUIRED test
reaches its milestone intact. The findings sit one layer down: **the contract states several
properties by value that no REQUIRED test and no gate step can see.** A build that departs from
them would be green on every check. Three of these are MED:
- the `DUE` cell is never checked in a non-UTC zone;
- the `!` overdue marker is never checked;
- the stored-datetime text format is never checked. Ground truth shows that #9, the test §6 names
  as its carrier, passes when the format is replaced with `isoformat()`.

None of the findings blocks the build. All of them are contract amendments: candidate REQUIRED
tests that the close packet can add before a rebuild.

**Behavior-axis verdict (predictive): findings.** 3 MED and 7 LOW against SD-01, plus 1 MED
against the satellite's README, which is outside the plan.

## Checks that came back clean

Each of these was verified against the files, not taken from a report:

- **Plan provenance.** The directive last changed at `a6bc39b` (11:34), before the plan's
  `Source-Commit: eeed449` (11:46). The satellite worktree is clean, so no amendment postdates the
  plan. `MILESTONE_PLAN_SD_01_Todo_CLI.md` is byte-identical to `SD_01_Todo_CLI.golden.md`.
- **REQUIRED-test arity.** §7.1 has 24 items. The milestones' acceptance criteria hold 24: M1 has
  #1–#13 and M2 has #14–#24. All are verbatim except M1 AC 13, which the planner **widened** to the
  exact `RuntimeError` message (see SD01-4). Each golden "REQUIRED test, by property" (#3, #4, #5,
  #9, #16, #19, #23, #24) is present in its owner's acceptance criteria.
- **Literal blocks.** The five fenced literals reach their milestones byte-identical: `pyproject.toml`,
  `__init__.py`, the schema, the §4.4 table and `__main__.py`.
- **Other enumerations.** These counts match the contract:

  | item | count |
  |---|---|
  | `Task` field table | 5 rows |
  | `TaskStore` methods | 5 |
  | subcommand table | 4 rows, every help string carried |
  | `run` table | 4 rows |
  | `main` catches | 2 |
  | §6 anti-patterns | 6, split 4 to M1 and 2 to M2 |

  The error strings, the `iso_datetime` message, and the 11 `@produces` literals are all present
  in their milestones.
- **The build tree's starting state.** `pyproject.toml` already equals §4.1 byte for byte. The
  `.venv` editable install points at this build's `src/` (`__editable__.todo-0.1.0.pth`). The
  venv has Python 3.15.2, aiosqlite 0.22.1, pydantic 2.14.4, pytest 9.2.0 and pytest-timeout
  2.4.0.
- **Persona agreement.** The coding persona agrees with §4.4 and §7.1: the
  `parse_arguments`/`main(argv)` pair, assert-by-equality on error lines, `cwd=tmpdir` and
  `timeout=10` on subprocesses, and `try/finally` around aiosqlite. The persona copy in the build
  matches the satellite's.
- **Global-section bleed.** None. Every non-global section is claimed by exactly one milestone.
- **Plan-warnings record.** No detector warnings and no hand edit. Its noted blind spot (a golden
  that names no tests) is covered above by the manual arity check.

## Findings: SD-01 Todo CLI

### SD01-1 (MED): Local-time rendering of `DUE` has no guard

**Claim.** §4.4 (`DUE`: "`due_at` in local time") and §5.1 ("shown in local time") prescribe local
rendering, and the published README states it. Nothing tests it.

**Mechanism.** The only checks that read a `DUE` cell run with the zone forced to UTC: §7.1 #19
(`monkeypatch.setenv("TZ", "UTC")`) and §7.2 step 3 (`TZ=UTC`). No other REQUIRED test asserts a
`DUE` cell: #18 checks only the `S` cell, and #20 checks only the title. So a `format_tasks` that
renders `t.due_at.strftime("%Y-%m-%d %H:%M")` in UTC, skipping v0's `.astimezone()`, passes all
24 tests and the gate. A user in CST would then see every due time 6 hours late.

**Recommendation.** Add a REQUIRED test in a fixed non-UTC zone. Set `TZ` to `Etc/GMT-2` (UTC+2),
call `time.tzset()`, and restore the zone on teardown. A task due `2030-01-31T17:00:00Z` must
render `2030-01-31 19:00` in its `DUE` cell.

**Mode 2 watch item.** Mutant: drop the local conversion in `DUE`. Predicted to survive.

### SD01-2 (MED): The `!` overdue marker has no guard

**Claim.** §4.4 prescribes `!` in the `S` cell for an overdue task, and the README states it. No
REQUIRED test and no gate step ever renders an overdue task.

**Mechanism.** These are the only places a table could show `!`:
- #18 asserts the `x` marker.
- #19 uses 2030 due dates, so nothing is overdue.
- #20 runs `list --overdue` over a past-due task but asserts only that the task's title appears.
- Gate step 3 lists only 2030 tasks. Its `list --overdue` runs on an empty `work.db`.

So a `format_tasks` that never emits `!` passes everything. So does one that swaps the precedence,
or calls `is_overdue` with a stale `now`. v0's own suite never tested the marker either.

**Recommendation.** Extend #20 or #19: the past-due task's row has `!` in its `S` cell, and the
future and undated tasks' rows have a space there.

**Mode 2 watch item.** Mutant: `"!"` → `" "`. Predicted to survive.

### SD01-3 (MED): The stored-datetime literal (`@produces: SD-01/storage.datetime_text`) is unguarded, and §6 names the wrong carrier

**Claim.** §4.3 states the stored text format by value: `%Y-%m-%dT%H:%M:%S.%f+00:00`, always six
fractional digits. §6 says #9 carries it. #9 does not.

**Mechanism.** This was checked on the build's venv against real SQLite text comparison:
- `isoformat()` drops a zero fraction (`2030-01-01T00:00:00+00:00`), but `'+'` (0x2B) sorts
  before `'.'` (0x2E).
- So consistent `isoformat()` UTC text is still in time order: 0 misorders across 360,000 sampled
  pairs.
- #9 under an `isoformat()` mutant returns `[1]`, which is a pass.

#9 kills only a format that drops the fraction entirely (`%S+00:00` returns `[]`). The
`.architect.md` rationale ("`…:00+00:00` would sort after `…:00.500000+00:00`") is therefore
factually wrong. The real hazards are:
- **Mixed formats.** Storage and the `now` parameter in different forms misorder at equal
  instants.
- **Non-UTC text.** This one is already killed by #8.

No REQUIRED test reads the stored column, so a build that stores with `isoformat()` departs from a
value the contract tags, and nothing sees it. The departure also matters across versions: rows
written by v0 and rows written by such a build would sit in one file in two formats.

**Recommendation.**
- Add a REQUIRED test that reads the raw columns through `store.db`. For a whole-second due time,
  `SELECT due_at FROM tasks` must equal `2030-01-01T00:00:00.000000+00:00`, and `created_at` must
  match `^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{6}\+00:00$`.
- Correct the `.architect.md` rationale.
- Keep #9: it is the real guard against dropping the fraction entirely.

**Mode 2 watch item.** Mutant: `_to_db` → `ensure_utc(v).isoformat()`. Predicted to survive #9 and
the whole suite.

### SD01-4 (LOW): The `TaskStore` lifecycle is pinned more narrowly than prescribed

**Claim.** §4.3 says `.db` raises when the store "is not open" and that `__aexit__` closes "on
every exit path". The golden's must-carry says `.db` "on a **closed** store raises exactly
`RuntimeError("TaskStore is not open; use 'async with'")`". Contract #13 tests only a store
"never opened", and only for the exception type.

**Mechanism.**
- The exact message reaches a test only because the planner widened M1 AC 13. That widening is
  this plan's, not the contract's, so a rebuild may synthesize #13 without it.
- Nothing tests `.db` after `async with` exits, either normally or by exception. Suppose
  `__aexit__` closes the connection but leaves `_db` set, or closes only when `exc_type is None`.
  Then #13 still passes:
  - in the first case, `.db` after exit returns a closed connection;
  - in the second, every `CliError` path (`done 9`) leaks a connection whose worker `Thread` is
    non-daemon. aiosqlite 0.22.1 creates it with no `daemon=`, and only `Connection.__del__`
    stops it.

  The persona's `try/finally` rule makes this unlikely, but nothing would detect it.

**Recommendation.** Amend #13. On a never-opened store, after a normal `async with` exit, and after
an `async with` exited by an exception, `.db` raises `RuntimeError` with the exact message.

**Mode 2 watch items.** Mutants: leave `_db` set after close; close only on clean exit.

### SD01-5 (LOW): Naive-means-local and the default `now` are pinned only by the host's zone

**Claim.** The naive-is-local-time property in #1, #8 and #2 bites only because this host is not
UTC. The default `now` of `list(overdue=True)` is pinned only to within a day.

**Mechanism.**
- The host is CST (`-0600`), so a naive-as-UTC mutant of `ensure_utc` is killed here. On a UTC
  host, such as CI or a container, #1 and #8 cannot tell naive-as-local from naive-as-UTC.
- #10 places its due times a day or more from now. A default `now` computed as naive local time
  and formatted without conversion would be up to 14 hours off. It survives #10 and #20 in any
  zone.
- Ground truth cleared a related suspicion: #19's `TZ=UTC` plus `time.tzset()` does **not** leak
  into `test_models.py` or `test_storage.py`, which pytest runs after `test_cli.py`. On this macOS
  host, the local offset returns to CST once monkeypatch removes `TZ`. I verified this by probe;
  I did not verify it on glibc.

**Recommendation.**
- Run #1 and #8 under the fixed non-UTC zone fixture from SD01-1.
- Add an overdue case close to now that uses the default `now`: a task due one minute ago is
  listed, and one due in an hour is not.

**Mode 2.** Record the host zone beside the `ensure_utc` mutant's verdict.

### SD01-6 (LOW): `format_tasks`'s width rules are checked only at the example's widths

**Claim.** §4.4 prescribes two widths:
- `ID` takes the wider of its longest id and `ID`;
- `DUE` takes the wider of its longest cell and `DUE`.

The only exact table, in #19, has single-digit ids, which the `ID` header out-widths, and a
16-character due cell.

**Mechanism.** A build that hard-codes the `ID` width as 2, or sizes `DUE` to 16 even when every
task is undated, passes #18, #19 and the gate. v0 sizes both columns dynamically.

**Recommendation.** Add a REQUIRED `format_tasks` test on constructed `Task` objects. Use ids
`[7, 100]` and an all-undated list. Assert exact output: for the undated case, the header is
`ID  S  DUE  TITLE`.

### SD01-7 (LOW): The persona's `default_factory` example names `created_at`, which the contract makes required

**Claim.** §4.2 makes `created_at` a required field, and M1 carries that table. The coding persona's
Data Model Protocol shows, as its CORRECT example,
`created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))`.

**Mechanism.** Every REQUIRED test passes `created_at` explicitly, as in #3's
`Task(id=1, title=…, created_at=…)`. So a build that follows the persona's habit is green
everywhere. That is a departure from a contract-stated default, and it is predicted to be
undeclared.

**Recommendation.** Add a REQUIRED test that `Task(id=1, title="t")` raises
`pydantic.ValidationError`. Habits beat specs, so also consider changing the persona's example
field name.

**Mode 2 watch item.** Read `models.py` for this.

### SD01-8 (LOW): M2 drops the scope of the traceback rule, which leaves it in tension with "no other exception is caught"

**Claim.** M2 lines 92–93 state two unscoped rules side by side: "`main` MUST NOT catch any other
exception types" and "Runtime errors MUST NOT emit Python tracebacks". In §6 the traceback rule is
scoped by its test numbers (#15, #16, #17), and §4.4 says "No other exception is caught". M2
dropped that scope.

**Mechanism.** A coder reconciling the two lines can add a final `except Exception` that prints
`todo: error: …`. Nothing tests that an unexpected exception propagates, so this departure from
§4.4 is green. The exit status does not change (an uncaught exception also exits 1); only standard
error does.

**Recommendation.** In §6, say "each runtime error of §7.1 #15–#17". Optionally add a test that
monkeypatches `TaskStore.list` to raise `KeyError` and asserts `pytest.raises(KeyError)` from
`main`.

### SD01-9 (LOW): "The package has no other modules" reaches neither milestone

**Claim.** §2's closed-set clause is in the planner's global slice, but neither `MILESTONE_1.md`
nor `MILESTONE_2.md` states it (grep: 0 hits).

**Mechanism.** For example, M2 could put `format_tasks` in a `formatting.py`. No test or gate step
lists `src/todo/`.

**Recommendation.** Add the clause to the golden's M2 must-carry, since M2 writes the last module.

**Mode 2.** List `src/todo/` and compare it with §2.

### SD01-10 (LOW): Parser display literals have no test

**Claim.** §4.4 states these values exactly, and M2 carries them, but no REQUIRED test or gate
step reads `--help` or the usage line:
- `prog`;
- `description`;
- the `--db` help;
- `metavar`s `PATH`, `COMMAND` and `DATETIME`;
- the 4 subcommand help strings and 3 argument help strings.

**Mechanism.** These are contract-stated values, so a departure is a finding and not kind 3. A
rebuild that paraphrases one has no detector. This build will most likely copy them, since they
sit in the M2 table.

**Recommendation.** Add a REQUIRED test that compares `parse_arguments(["--help"])` output and
`["add", "--help"]` output with fixed `COLUMNS`, or that asserts each help string is present.

## Outside the plan: the satellite's README (for the Project Architect)

### R-1 (MED): The README's install and development commands name the `test` extra, which D2 removed

**Claim.** The README is unchanged since `v0-one-shot` and is published (`hard-assets.toml`:
`carry`, `publish = true`). Its lines 12 and 73 tell users to `pip install -e '.[test]'`. After D2,
`pyproject.toml` declares only `dev`.

**Mechanism.** A user who follows the README gets the package without pytest. pip should warn that
the extra `test` is not provided, but I did not run it. The `.architect.md` treats a README claim
the code contradicts as release-blocking, but gate step 3 replays only the walkthrough, so it
cannot see this.

**Recommendation.** Change both lines to `.[dev]`. This is the architect's file, not a build
amendment.

## Predictions for Mode 2

**Amendable declarations** I expect the retrospectives to raise, or to miss:
- the after-close and exact-message scope of #13 (SD01-4);
- the placeholder `id` used to validate in `add`. The contract says "by building a `Task`", and
  `Task` requires `id`, so the builder must choose one. That is an interior silence (v0 uses `0`);
- the `created_at` default (SD01-7), predicted undeclared if it happens;
- the reconciliation of M2 lines 92–93 (SD01-8).

**Guards Mode 2 should mutate** (part 2):

| guard | prediction |
|---|---|
| `_to_db` → `isoformat()` | survives |
| `!` → `" "` | survives |
| `DUE` rendered in UTC | survives |
| `ID` and `DUE` widths hard-coded | survive |
| `_db` left set after close; close only on clean exit | survive |
| `created_at` given a `default_factory` | survives |
| a catch-all `except Exception` in `main` | survives |
| default `now` off by the local offset | survives |
| `ensure_utc` naive → UTC | killed on this CST host only |
| sanity: title validator → v0's `Field(min_length=1)` | killed by #3, #4, #16 |
| sanity: `main` catching `SystemExit` | killed by #14, #22 |

**The oracle's suite.** I expect it to pass in full on a correct build. Its 22 tests call only
`main`, `Task` and `TaskStore`. None imports `build_parser` (D1), and none asserts the
`"   "`-accepting behaviour that D3 reversed. So a failure there is unlikely to trace to D1–D6, and
should be graded as a finding first.

## Watch items carried forward

This is the project's first review, so no watch items came in. All the items above go forward
with status **still-predicted**. Each MED closes only when the contract is edited, not when the
build passes.

| item | status |
|---|---|
| SD01-1 `DUE` local time | still-predicted |
| SD01-2 `!` marker | still-predicted |
| SD01-3 stored text format, and §6's carrier claim | still-predicted (the #9 non-carry is confirmed by ground truth) |
| SD01-4 `TaskStore` lifecycle / #13 | still-predicted |
| SD01-5 zone-dependent guards, default `now` | still-predicted; the `tzset` leak is cleared by ground truth on this host |
| SD01-6 width rules | still-predicted |
| SD01-7 `created_at` default | still-predicted |
| SD01-8 traceback-rule scope | still-predicted |
| SD01-9 no other modules | still-predicted |
| SD01-10 parser display literals | still-predicted |
| R-1 README extra | still-predicted (outside the build) |

**Behavior-axis verdict (predictive): findings.**
