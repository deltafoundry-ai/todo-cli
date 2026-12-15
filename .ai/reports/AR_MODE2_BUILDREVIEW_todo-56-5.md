# Adversarial Review, Mode 2 (build review): todo-56-5

**Build:** `todo-56-5`, the first build of the `todo` satellite to run. Planned from SD-01 Todo CLI
as amended at `ca71577`, at satellite commit `3e3d1b6` (plan commit `bcf1af5`). Milestones
`28cfc94` (M1) and `2a3e575` (M2); gate commits `bd18bac` and `826bc2f`. 2 milestones, full build
(not scoped).

**Read:**
- the brief `REVIEW_BRIEF_todo-56-5.md`;
- SD-01's front door, contract, golden and `.architect.md`;
- `AR_MODE1_PREREVIEW_todo-56-5.md`, `PLAN_WARNINGS_todo-56-5.md` and `CLOSE_PACKET_todo-56-4.md`;
- the gate report `GATE_SD_01_Todo_CLI_todo-56-5.md`, the gate script, its run log, `RUNS.md` and
  `CLEANUP.md`;
- the anchor record;
- the build's `.ai/RETROSPECTIVE.md`, `src/todo/`, `tests/` and git log;
- the oracle `v0-one-shot` (`src/`, `tests/`).

**Environment:** everything ran host-direct from the build root, with the build's `.venv` (Python
3.15.2, pydantic 2.14.4, aiosqlite 0.22.1, pytest 9.2.0). Standard input was `/dev/null`, and every
command had a timeout. The host zone is **CST (`-0600`)**, which matters for the `ensure_utc` and
default-`now` mutants.

**Reviewed:** 2026-12-15.

**Pool record:** `AR_MODE2_POOL_todo-56-5.json` (beside this report; 44 entries).

## Summary

The build is correct everywhere the contract states a value that I could check.
- **Contract text.** Every literal block is byte-identical to the contract: `pyproject.toml`,
  `__init__.py`, the schema and `__main__.py`.
- **The suites.** All 31 REQUIRED tests are present: 40 test cases, all passing. The oracle's suite
  (v0's `test_cli.py` and `test_storage.py`) passes 22 of 22 against the build.
- **The gate.** It was honoured: I audited it predicate by predicate, and every row's evidence is in
  its log.
- **The todo-56-4 amendment holds.** Each amended guard kills the mutant the pre-review named.
  SD01-1 to SD01-9 and the help-string half of SD01-10 now close.

What remains is LOW, and it is of two kinds:
- **Guard gaps the pre-review predicted, now confirmed by surviving mutants.** These are SD01-10's
  residual, SD01-11, SD01-13 and SD01-14, plus three values the contract states that no test reads.
  The build reproduces each value correctly. A rebuild that drifts on any of them is green
  everywhere.
- **Three contract-level defects that probes found, which the build reproduces faithfully from
  v0.** These are a traceback for an out-of-range unknown id, a due time out of range reported as an
  empty title, and a broken stdout reported as a database error.

No part-3 guard was lost: nothing was killed by the oracle's suite and missed by the build's.
**Promotion:** the release threshold (`hard-assets.toml` `[satellite]`) is "the gate PASS, or a
FAIL the Operator accepted; the build review read; the close packet committed". Nothing in this
report adds to that bar.

**Behavior-axis verdict: findings.** There are 7 LOW findings against SD-01, all candidate
amendments. None is MED, none blocks, and none is a defect in how the build reproduces the contract.

## Givens

None is absent.

| given | state | how I used it |
|---|---|---|
| Gate report, script, log | present; PASS, 18 rows | audited (below) |
| Anchor record | present; CARRIED 10, SHARED 1 | the SHARED tag (`SD-01/storage.datetime_text`) gets no verdict. I verified it by hand: `_DT_FORMAT` is byte-equal to §4.3, and P1-01 is killed by #11 |
| Retrospectives | present for M1 and M2; each says "No declarations" | followed (below) |
| Plan warnings | present; W-1 | watch item (below) |
| `interior` rows | the placeholder `id` in `add` (todo-56-4 close packet) | the build uses `id=0`, as v0 does; no divergence |
| Ledger, interface catalogue | not kept / not applicable (brief) | — |

**A process note.** I first ran `deltactl eval anchors --build todo-56-5` to see the per-tag
verdicts, and that rewrote the anchor record. Only `recorded_at` changed (18:52:41 → 19:00:31),
and I restored the file with `git checkout`. The per-tag listing came from a second run with
`--milestones-dir … --all`, which records nothing. The committed record is unchanged.

### Gate audit (§7.2 against `scripts/verify_sd_01_todo_cli.py`)

Each predicate of §7.2 is implemented as stated:
- **Step 1.** The script parses the summary for passed ≥ 1, and for zero failed, errors, skipped,
  xfailed and xpassed, and requires exit 0.
- **Step 2.** It checks for `todo.db` in the build root.
- **Step 3.** It uses a new temporary directory with `TZ=UTC`, compares each line of standard
  output exactly, and then checks that both files exist.
- **Step 4.** Each error case is its own row:
  - `done 9`, `add ""` and `add "   "` are compared by equality;
  - `--due tomorrow` is checked by "contains";
  - the no-argument case checks the exit status only;
  - the database error checks "starts with" and the absence of `Traceback`.
- **Step 5.** It checks exact output with the temporary directory as the working directory.
- **Step 6.** It checks that the version comparison prints `True`.
- **Step 7.** It checks the set of `*.py` files and that there is no subdirectory other than
  `__pycache__`.

The log matches the report row for row. `CLEANUP.md` records a clean tree, and the build root holds
no leftover `todo.db`.

One property of the script matters below (AR2-3). `child_env` strips `TZ`, so step 1 runs the suite
in the **host's** zone.

### Declarations and probes from the retrospectives

- Both milestones declare nothing. I read the code for every choice the retrospectives call
  internal:
  - the `_to_text` and `_row_to_task` helpers;
  - the re-read after insert;
  - `__aenter__` closing the connection on a failed schema step;
  - the `from __future__` import;
  - `rm` as `run`'s fall-through branch.

  None changes behaviour a caller can see (see *Observations*).
- M1's *Future Improvements* line (add `pytest-asyncio`) is answered by the code: the tests use
  `asyncio.run`, which the `dev` extra supports. It is not a gap.
- **Commits that are not `plan:` or `feat: MILESTONE_`:**
  - `a0b4752`, the scaffold, which predates the plan;
  - `bd18bac` and `826bc2f`, the gate's own commits.

  There is no hand-edit, and no pause raised a release-candidate question.

### The pre-review's predicted declarations

None materialised:
- **The zone mechanism in M2 (SD01-12).** The coder re-derived it correctly. All three test files
  define their own fixture, `setenv; tzset; yield; monkeypatch.undo(); tzset`, which follows §5.3's
  order. There is no `conftest.py`.
- **§2's module list in M1 (W-1).** It was not declared.
- **An equality assertion on the database error.** The build asserts `startswith(...)` plus
  `repr(path) in err`, not equality, so it does not hard-code SQLite's message.

## Findings: SD-01 Todo CLI

All are LOW. Each is a candidate amendment for the Project Architect.

### AR2-1 (LOW): The two `@produces` error texts are still checked only in part (SD01-11 confirmed)

**Claim.** §4.4 states the `--due` error message and the database error by value
(`SD-01/cli.iso_datetime`, `SD-01/cli.main_db_error`). Part of each is read by no test and no gate
step.

**Mechanism.** These mutants survived the build's suite, the oracle's suite and the gate script:
- **P2-01** replaces the example in the `--due` error, `(example: 2030-01-31T17:00 or
  2030-01-31T17:00:00+02:00)`, with `(example: 2030-01-31)`. #17 and step 4 check only
  `invalid ISO-8601 datetime: '<text>'`.
- **P2-03** drops `: {exc}` from the database error. #20 and step 4 check only the prefix.
- **P2-02** drops the `!r`. It *is* killed, by the build's own `assert repr(path) in err`
  (`tests/test_cli.py:83`). §7.1 #20 does not require that assertion, so the guard is the coder's,
  not the contract's. A rebuild that writes #20 as stated loses it.

**Recommendation.** As in Mode 1:
- **#17:** assert the full message tail, ending with the example.
- **#20:** assert `err.startswith(f"todo: error: cannot use database {db!r}: ")`. This pins the
  `!r` and the separator without pinning SQLite's wording.

**Ring:** isolation. **Evidence:** mutant.

### AR2-2 (LOW): `prog` and the three metavars are unguarded (SD01-10 residual confirmed)

**Claim.** §4.4 states `prog="todo"` and the metavars `PATH`, `COMMAND` and `DATETIME`. Each can be
dropped with everything still green.

**Mechanism.**
- **The mutants.** P2-04 (no `prog=`), P2-05 (no `metavar="PATH"`), P2-06 (no `metavar="DATETIME"`)
  and P2-07 (no `metavar="COMMAND"`) survive the build's suite, the oracle's suite and the gate.
- **The usage text changes.** The build prints `usage: todo [-h] [--db PATH] COMMAND ...` under
  `python -m todo --help`. Without the metavars it prints `--db DB` and `{add,list,done,rm}`.
- **Gate step 4 sees the change but does not read it.** Its no-argument case receives the message
  `the following arguments are required: COMMAND` and checks only the exit status.

These are values the contract states, so they are not kind 3.

**Recommendation.** Extend #31:
- the `--help` output contains `usage: todo ` and `--db PATH`;
- `main([])`'s standard error contains `required: COMMAND`;
- the `add --help` output contains `--due DATETIME`.

**Ring:** isolation. **Evidence:** mutant.

### AR2-3 (LOW): The default-`now` guards bite only on a host that is not UTC (SD01-13 confirmed)

**Claim.** #13 (`list(overdue=True)` with no `now`) and #2 (`is_overdue()` with no `now`) kill a
local-wall-time `now` only when the host's offset is not zero.

**Mechanism.**
- **On this CST host** both mutants are killed:
  - **P1-13** labels local wall time as UTC in `TaskStore.list`; #13 kills it;
  - **P1-14** passes a naive UTC `now` through `ensure_utc` in `is_overdue`; #2 kills it, and so
    does the oracle's `test_task_is_overdue`.
- **Under `TZ=UTC`** the same two mutants survive the build's suite *and* the oracle's suite
  (follow-ups F-01 and F-02).
- **The gate cannot cover this.** It runs step 1 in the host's zone (`child_env` strips `TZ`), so on
  a UTC host it is blind too.
  (The gate script's step-2 row also failed on F-01 and F-02, because of a leftover `todo.db` that an
  earlier mutant had written; see *Observations*. It is not evidence about these mutants.)

**Recommendation.** State #2 and #13 "in the fixed zone". `Etc/GMT-2`'s 2 h exceeds both margins
(±1 min and +1 h for #13, ±1 h for #2), so both mutant forms are killed on any host.

**Ring:** isolation. **Evidence:** mutant (follow-up).

### AR2-4 (LOW): An unknown id beyond SQLite's integer range ends in a traceback (contract self-contradiction)

**Claim.** §4.4's exit table gives "`1` for an unknown task id", and §6 forbids "a traceback for a
runtime error of §4.4's exit table". Yet `todo done 99999999999999999999` (or `rm
9223372036854775808`) prints a Python traceback ending
`OverflowError: Python int too large to convert to SQLite INTEGER`, and exits `1` as an uncaught
exception.

**Mechanism.**
- `id` is `type=int`, which is unbounded.
- The value reaches `aiosqlite`, which raises `OverflowError`.
- §4.4 says `main` catches only `CliError`, `sqlite3.Error` and `OSError`, and "No other exception
  is caught". So the build is right to propagate it, and the two clauses contradict each other for
  this input.

v0 behaves identically (probed). This is a contract defect, not a build defect.

**Recommendation.** The Operator's choice:
- **(a)** an `id` type that rejects values outside `1 … 2**63-1` as an invalid command line
  (exit 2);
- **(b)** `run` treats such an id as unknown (`CliError("no task with id …")`, exit 1).

Pin either choice with a §7.1 case.

**Ring:** isolation. **Evidence:** probe.

### AR2-5 (LOW): A due time that cannot be converted to UTC is reported as an empty title

**Claim.** The error message names the title when the title is fine and the due time is the problem.

**Mechanism.**
- §4.3's `add` validates `title` *and* `due_at`.
- §4.4 maps every `ValidationError` from the store to `CliError("title must not be empty")`.
- On this CST host, `todo add x --due 9999-12-31T23:00` parses (`fromisoformat` succeeds).
  `ensure_utc` then overflows the year (`year must be in 1..9999, not 10000`), and pydantic wraps
  that as a `ValidationError`. The command prints `todo: error: title must not be empty` and exits
  `1`.
- Under `TZ=Etc/GMT-2`, `--due 0001-01-01T00:30` does the same.

v0 behaves identically (probed). The build follows the contract.

**Recommendation.** Either:
- `iso_datetime` rejects a value that `ensure_utc` cannot convert (argparse, exit 2, with the
  `invalid ISO-8601 datetime` message); or
- `run` maps only a title error to the title message.

**Ring:** isolation. **Evidence:** probe.

### AR2-6 (LOW): `main`'s `OSError` arm reports a broken standard output as a database error

**Claim.** The one path I found that reaches the `OSError` arm is not a database failure.

**Mechanism.**
- §4.4 puts `print(asyncio.run(run(args)))` inside the `try`.
- With a list longer than the pipe buffer (3 000 tasks), `todo --db big.db list | head -1` prints
  the header, then
  `todo: error: cannot use database 'big.db': [Errno 32] Broken pipe`, and exits `1`.
- v0 does the same (probed).
- No test reaches the arm. P2-12, which drops `OSError` from the `except`, survives every suite and
  the gate, because #20 raises `sqlite3.OperationalError`.
- I found no database path that raises `OSError`: a missing directory, a directory path and a file
  that is not a database each raise `sqlite3` errors. So the arm's only caller I could find is the
  case it mislabels.

**Recommendation.** Decide what a closed pipe should do, then pin it. For example, `print` outside
the `try`, so that `OSError` is caught only around the store, with a §7.1 case for an `OSError` the
contract means. Or drop `OSError` from the arm if none is meant.

**Ring:** isolation. **Evidence:** probe, then a mutant.

### AR2-7 (LOW): Further contract-stated values with no guard (SD01-14 confirmed, and two Mode-1 predictions)

The build reproduces each value. No REQUIRED test or gate step reads it, so a rebuild may drift
silently. Every mutant named below survived the build's suite, the oracle's suite and the gate.

| value (contract) | mutant | build has it | caller that can see a drift |
|---|---|---|---|
| `cli.py`'s closing guard `if __name__ == "__main__": sys.exit(main())` (§4.5) | P2-08 deletes it | yes; `python -m todo.cli --db c.db add hi` prints `Added task 1: hi` | `python -m todo.cli` users; no in-repo caller |
| `pyproject.toml` and `__init__.py` "exactly this" (§4.1) | read; no mutant | byte-identical | packaging; no check |
| "`due_at` earlier than `now`", strict, in SQL and in `is_overdue` (§4.2, §4.3) | P2-09 (`<=` in SQL), P2-10 (`<=` in `is_overdue`) | yes | a due time equal to `now` to the microsecond; practically unreachable through the CLI |
| `now` compared in the §4.3 UTC text form (§4.3, golden M1 must-carry) | P2-11 formats `now` without `ensure_utc` | yes | `TaskStore.list(now=<non-UTC aware>)`; the CLI passes no `now`, and no in-repo caller does |

**Grading.** These are values the contract states, so a drift is not kind 3. The last two have no
production reader today, which is why they are LOW.

**Recommendation.** Each costs one line:
- a §7.1 case that runs `python -m todo.cli` (or drop the guard from §4.5 if nobody needs it);
- a gate step that byte-compares the two §4.1 files with the contract;
- extend #10 with a task due exactly at `now` (not listed) and a `now` given at `+02:00`.

**Ring:** isolation. **Evidence:** mutant (the `pyproject.toml` row: read).

## Observations (not findings)

- **Kind 4: `__aenter__` closes the connection when the schema step fails;** v0 did not. P2-17
  removes the cleanup and survives everything. A probe of v0 with a non-database file exits cleanly,
  so I found no caller that sees the difference. If the Project Architect wants the property, §4.3
  could state it.
- **Kind 3.** None of these can be reached through the CLI, or each reads only a foreign database:
  - `run` treats any command that is not `add`, `list` or `done` as `rm`. v0 checks `rm` explicitly
    and asserts otherwise, but argparse admits only the four commands.
  - `ensure_utc` also treats `utcoffset() is None` as naive.
  - `_row_to_task` tests `due_at is not None`, where v0 tests truthiness. They differ only on an
    empty-string `due_at`.
- **Default-database writes under a regression.** #27 (`main([])`) and the build's extra
  `test_single_writer_style_cli_uses_run_result` (`main(["list"])` with `run` patched) both run in
  the suite's working directory with the default `--db`.
  - Under P3a-07 (`required=False`), `main([])` opened `todo.db` in the build root. I removed it
    (0 rows, created during my run).
  - Gate step 2 would catch such a leftover.
  - Running #27 after `monkeypatch.chdir(tmp_path)` would keep §5.2 true for any build.
- **The overdue tie-break** (`ORDER BY due_at, id`). P2-13 drops `id` and survives, because #12 has
  no two overdue tasks due at the same instant. I did not establish whether SQLite's order for ties
  makes the mutant equivalent. The contract states the order, so AR2-7's #10 extension could add a
  tie.

## Watch items

Items marked closed are reported here once and not carried further.

| item | status |
|---|---|
| SD01-1 `DUE` local time | **closed**: P1-03 killed by #23 |
| SD01-2 `!` marker | **closed**: P1-02 killed by #24 |
| SD01-3 stored text form | **closed**: P1-01 (`isoformat()`) killed by #11. The oracle's suite does not kill it, as `.architect.md` predicts |
| SD01-4 `TaskStore` lifecycle | **closed**: P1-06 (not cleared) and P1-07 (not cleared on exit by exception) killed by #16 |
| SD01-5 zone-fixed guards | **closed** for #1 and #9: P1-12 killed by #1, and by the oracle's `test_due_roundtrip_with_offset_and_naive`. The default-`now` part continues as SD01-13 |
| SD01-6 widths | **closed**: P1-04 and P1-05 killed by #25 |
| SD01-7 `created_at` default | **closed**: P1-08 killed by #4 |
| SD01-8 catch-all | **closed**: P1-09 killed by #30 |
| SD01-9 no other modules | **closed**: P1-10 (`fmt.py`) fails gate step 7. The suites rightly survive it |
| SD01-10 parser literals | help strings **closed** (P1-11 killed by #31); `prog` and metavars **confirmed-in-build**, now AR2-2 |
| SD01-11 error texts | **confirmed-in-build**, now AR2-1 |
| SD01-12 §5.3 mechanism not held by M2 | **still-predicted**. This build's fixtures follow §5.3's order in all three files, so it did not bite here. The contract is unchanged, so a rebuild on glibc can still leak the fixed zone |
| SD01-13 default-`now` guards host-dependent | **confirmed-in-build**, now AR2-3 |
| SD01-14 unread exact files and the `__main__` guard | **confirmed-in-build**, now AR2-7 |
| W-1 M1 cites §2's list | **cleared by ground truth**: no test in `tests/` lists or globs `src/todo/` |

## Yield and cost

**The mutation set by part.** Every mutant ran in place in the build root, the canonical working
directory, with a fresh `PYTHONPYCACHEPREFIX`. The original bytes were restored after each, and the
tree was clean at the end. Each mutant ran the build's suite and then the oracle's suite, serially,
with `-x`. The build's files were listed as `test_models`, `test_storage`, `test_cli`; the baseline
runtimes are all under 0.1 s. The gate script (run directly, not through `deltactl`) ran on every
mutant the build's suite did not kill.

The suites took 44 s in all, and the pass 69 s wall-clock.

| part | mutants | suite runs | gate runs | suite time | findings |
|---|---|---|---|---|---|
| 1: the amendment guards (ca71577) | 14 | 28 | 1 | 14.0 s | none; 13 killed by the suite, P1-10 by gate step 7 |
| 2: Mode-1 watch items, predictions, sanity | 18 | 36 | 13 | 19.3 s | AR2-1, AR2-2, AR2-7; 13 survivors |
| 3: drawn (pool a, seed `56005`) | 10 drawn: 9 mutants, 1 covered (by P1-12) | 18 | 0 | 8.5 s | none; no differential |
| 3: widened | 0 | — | — | — | — |
| follow-ups (`TZ=UTC`) | 2 | 4 | 2 | 2.2 s | AR2-3 |

- **The sanity mutants were killed:** P2-14 (v0's `min_length=1`) by #3, and P2-15 (`main` catching
  `SystemExit`) by #17. No kill rested on a timeout.
- **Part 2 had no hand-edit rows to restore:** the plan was accepted as written.
- **Pool (a)** is the 19 v0 test names the build does not define: 21 v0 functions, less
  `test_add_and_get` and `test_remove`. The 9 undrawn are recorded as `not sampled`.
- **Pool (b) is empty:** this is the first Mode 2 review of SD-01. The next review's pool (b) is the
  10 drawn entries, all killed by the oracle's suite, listed in the pool record.

**Each finding's evidence:**
- AR2-1, AR2-2: mutant.
- AR2-3: mutant (follow-up).
- AR2-4, AR2-5: probe.
- AR2-6: probe, then mutant (P2-12).
- AR2-7: mutant; the §4.1 files by read.

**Widenings:** none. No drawn guard survived.

**Slices:** none. There was one pass with one driver.

**Steps skipped or added:**
- **Skipped:**
  - the parent-suite step in a container, which the brief replaces with the oracle's suite;
  - the build-planner probe over shipped goldens, which is a framework-build probe;
  - the interface, ledger and logger checks (the brief makes them not applicable);
  - the `FRAMEWORK_DISCIPLINE` §3.6 live-boundary audit of §7.2 (the brief makes that document
    context only).
- **Added:**
  - the oracle's suite ran on every mutant, not only where its verdict is used, because it costs
    0.3 s;
  - the gate script ran on every survivor of the build's suite.
