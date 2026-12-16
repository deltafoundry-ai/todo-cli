# Adversarial Review, Mode 2 (build review): todo-56-6

**Build:** `todo-56-6`, the second build of `todo` to run, and the candidate for v0.1.1.
- **Directive:** SD-01 Todo CLI as amended at `4141bab`, `92d507f` and `37a2070`.
- **Plan:** commit `d6ea06f`, made from `f10a145`, then the hand-edits `91f530f` and `db722d9`. The
  plan source is `37a2070`.
- **Commits:** milestones `4df5118` (M1) and `517be1f` (M2); gate commits `8953072` and `f27251c`.
- **Shape:** 2 milestones, a full build (not scoped).

**Read:**
- the brief `REVIEW_BRIEF_todo-56-6.md`;
- SD-01's front door, contract, golden and `.architect.md`;
- `AR_MODE1_PREREVIEW_todo-56-6.md` and `PLAN_WARNINGS_todo-56-6.md`;
- the todo-56-5 build review, its pool record and its close packet;
- the gate report, the gate script, its run log, `RUNS.md` and `CLEANUP.md`;
- the anchor record;
- the build's `.ai/RETROSPECTIVE.md`, milestones, synthesis prompts, `src/todo/`, `tests/` and
  git log;
- the oracle (todo-56-5: this repository's `src/` and `tests/`);
- `README.md` and `hard-assets.toml`.

**Environment:**
- Host-direct, from the build root, with the build's `.venv`: Python 3.15.2, pydantic 2.14.4,
  aiosqlite 0.22.1, pytest 9.2.0, SQLite 3.54.1.
- Standard input was `/dev/null`, and every command had a timeout.
- The host zone is **CST (`-0600`)** with `TZ` unset. The two default-`now` mutants ran with
  `TZ=UTC`, the hardest case for them.
- The oracle's suite was copied to `ptests_parent/` for the pass and deleted afterwards. The build
  tree is clean (`git status` empty, no `todo.db`).

**Reviewed:** 2026-12-16.

**Pool record:** `AR_MODE2_POOL_todo-56-6.json` beside this report: 70 entries, seed `56006`.

## Summary

The build reproduces the contract. Every amendment since todo-56-5 holds on it.
- **Code.** It is the oracle plus departures A1–A4, with private names changed. `__init__.py`,
  `__main__.py` and the schema are byte-identical to the contract. `pyproject.toml` is
  byte-identical to the build's first commit, `version = "0.1.1"` included.
- **Suites.** All 34 REQUIRED tests are present, in 53 cases, all passing. The oracle's suite passes
  40 of 40 against the build, so no failure needed triage against A1–A5.
- **The gate was honoured.** I audited it predicate by predicate. Its leftovers are clean.
- **Every part-1 mutant is killed except one.** The four survivors the pre-review predicted (A1's
  lower bound, A2's `OverflowError` arm, the two "nothing else" drifts, the version) are now killed,
  by #32, #33, #30 and gate step 8. The exception is the tie-order mutant, which is equivalent on
  this engine. SD01-15 to SD01-20 and AR2-1 to AR2-6 close.

What remains is five LOW findings:
- **One contract defect** that the build and the oracle share. A due time that `add` accepts can
  make every later `list` end in a traceback (AR3-1).
- **One guard that promotion would lose.** M2 dropped §7.1's "each through `main([...])`" preamble,
  so the build's #22 never runs `main`. The oracle's `test_table_example_utc` kills a mutant that
  the build's suite misses (AR3-2). Gate step 3 still catches it.
- **Three values with weaker guards than they appear to have:**
  - three §4.2 properties that only the build's own unrequired tests guard (AR3-3);
  - `iso_datetime`'s stated return value, which M2 softened and nothing reads (AR3-4);
  - gate step 8, which compares `pyproject.toml` as text, so a CRLF rewrite passes (AR3-5).

**Promotion.** The release threshold (`hard-assets.toml` `[satellite]`) is "the gate PASS, or a FAIL
the Operator accepted; the build review read; the close packet committed". The gate passed. This
report adds nothing to that bar. AR3-2's lost guard is a close-packet item under precondition 7, not
a promotion block.

**Behavior-axis verdict: findings.** There are 5 LOW findings against SD-01. None blocks, and none
is a defect in how the build reproduces the contract.

## Givens

None is absent.

| given | state | how I used it |
|---|---|---|
| Gate report, script, log, `RUNS.md`, `CLEANUP.md` | present; PASS, 22 rows | audited (below) |
| Anchor record | present; CARRIED 11, SHARED 1 | I listed the verdicts per tag with `--milestones-dir … --all`, which records nothing; the committed record is unchanged. The SHARED tag is `SD-01/storage.datetime_text`. I checked it by hand: `_DT_FORMAT` is byte-equal to §4.3, and P2-05 (`isoformat()`) is killed by #11 |
| Retrospectives | M1 and M2 each say "No declarations"; 2 *Future Improvements* lines | followed into the code (below); M2's line is AR3-4 |
| Plan warnings | present; no detector warning; the golden defect was fixed by `92d507f`/`91f530f` | its watch item (M1 rewriting `pyproject.toml`) is closed below |
| `interior` rows | the placeholder `id` in `add` (todo-56-4) | the build uses `id=0`, as the oracle does; no divergence |
| Ledger, interface catalogue, module logger | not kept / not applicable (brief) | — |

### Gate audit (§7.2 against `scripts/verify_sd_01_todo_cli.py`)

Each predicate of §7.2 is implemented as stated:
- **Step 1.** It requires exit 0, at least one passed, and zero failed, errors, skipped, xfailed and
  xpassed, parsed from the summary line.
- **Step 2.** It checks for `todo.db` in the build root.
- **Step 3.** It runs in a new temporary directory with `TZ=UTC`. It requires exit 0 and standard
  output equal byte for byte, for each of the six commands. Then it requires both files.
  - The example table is lifted from the contract.
  - Standard error is not checked, and §7.2 does not ask for it.
- **Step 4.** Each case runs in its own temporary directory and gets its own row.
  - Equality for the three exact lines and for the out-of-range id.
  - "ends with" for `--due tomorrow`.
  - "contains" for the missing command.
  - "starts with" plus no `Traceback` for the database error.
- **Steps 5–7.** These are as §7.2 states them.
- **Step 8.**
  - Three rows: the tree against the first commit; that copy against §4.1's block with any
    `version = "…"` line; `__init__.py` against §4.1's block, as bytes.
  - The block is lifted from the contract.
  - **One gap:** rows 1 and 2 compare decoded text, not bytes (AR3-5).

Other checks:
- The log matches the report row for row. `CLEANUP.md` records a clean tree, and the build root held
  no `todo.db` before my run.
- The report's two demonstrations of failure are sound. The script fails against the promoted code
  (A1) and against a `0.1.0` clone (step 8). I reproduced the second as P1-10.
- Step 1 runs in the host's zone. That no longer matters: #2 and #13 now fix the zone themselves,
  and P1-18 and P1-19 are killed under `TZ=UTC`.

### Declarations, retrospectives and commits

- **Declarations.** Neither milestone declares anything. The M1 choices its retrospective calls
  internal change nothing a caller can see:
  - `add` re-reads the row through `get`;
  - `mark_done` returns `get` after its `UPDATE`;
  - the helper names are private.
- **M1's *Future Improvements* line** (`pytest-asyncio`) is the line todo-56-5 declined. The tests
  use `asyncio.run`.
- **M2's *Future Improvements* line** asks whether `iso_datetime` returns the value as parsed or as
  converted. The contract answers it ("returns `datetime.fromisoformat(text)`"), but M2's
  specification does not. It became AR3-4.
- **Commits that are not `plan:` or `feat: MILESTONE_`:** the scaffold `b52b34b`, and the gate's
  `8953072` and `f27251c`. There are three `plan:` commits: the plan and the two hand-edits. No
  pause raised a release-candidate question. The Foreman's state records none, and no
  retrospective requests one.
- **The hand-edits.**
  - `91f530f` is backed by the golden amendment `92d507f`.
  - The carried-text and M1 hunks of `db722d9` are backed by `37a2070`.
  - Its two SD01-20 hunks (M2 lines 46 and 103) have no directive behind them, so a re-plan can
    bring the misstatements back. They can only fail loudly, against #22's literal (pre-review
    SD01-20).

### The pre-review's predictions

- **Amendable declarations:** "at most one, unless the plan is hand-edited first". It was
  hand-edited, and there are none.
- **The prediction table:** every row came out as predicted, except the survivors, which the
  amendment turned into kills. P1-23 (the tie) is the row the pre-review left open. It is
  equivalent (see *Observations*).

## Findings: SD-01 Todo CLI

All are LOW, and each is a candidate amendment for the Project Architect.

### AR3-1 (LOW): A due time that `add` accepts can make every later `list` end in a traceback

**Claim.** A2 refuses a due time that `ensure_utc` cannot convert to UTC. Display needs a second
conversion, to local time, and nothing refuses a value that fails it. Such a task makes every later
`list` (and `list --overdue`, while the task is listed) end in an `OverflowError` traceback. That
holds until the user removes the task by id.

**Mechanism.** Probed on the build, in a temporary directory:
- **East of UTC.**
  - `TZ=UTC todo --db e.db add far --due 9999-12-31T23:00:00Z` prints `Added task 1: far` and exits 0.
    `ensure_utc` is the identity here, so A2 does not fire.
  - `TZ=UTC todo --db e.db list` shows the task.
  - `TZ=Etc/GMT-2 todo --db e.db list` ends in a traceback,
    `format_tasks`: `task.due_at.astimezone()` → `OverflowError: date value out of range`.
- **West of UTC.** On this CST host, with no `TZ` set:
  - `todo --db w.db add early --due 0001-01-01T00:00:00Z` exits 0.
  - Every later `list` ends in the same traceback, including after `add other`.
  - So does `list --overdue`, because the task is overdue.
- **The oracle.** todo-56-5 (`v0.1.0`) behaves identically (probed with its own `todo`).
- **No add-time check can see it.** The zone in force at display time need not be the zone in force
  at `add`.
- **The contract's own rules.** The traceback is not one of §4.4's exit-table errors. `main`
  catches "nothing else", so the build is right to let it propagate. But the outcome is the one A2
  set out to remove: a due-time input whose error surfaces later, in the wrong place, here as a
  traceback.

**Recommendation.** The Operator's choice. Both options pass every current test.
- **(a) Render a `DUE` cell that local time cannot hold.**
  - `format_tasks` falls back to the UTC value for such a cell, for example, or to `-`.
  - This covers any display zone, and databases that already hold such a row.
  - Pin it with a §7.1 case: in the fixed zone, `list` over a task seeded with
    `due_at=9999-12-31T23:00:00Z` returns `0`.
- **(b) Widen A2's refusal.** `iso_datetime` would also refuse a value whose UTC instant is within
  one day of either end. Real offsets lie between −12 h and +14 h. This leaves rows already stored
  untouched.

**Ring:** isolation. **Evidence:** probe.

### AR3-2 (LOW): #22 bypasses `main` because M2 dropped §7.1's command-line preamble; promotion would lose one guard

**Claim.** §7.1 opens the command-line tests with "**each through `main([...])` on a `tmp_path`
database unless it says otherwise**". That sentence is in `MILESTONE_2.prompt.md` (line 373), but
M2 does not hold it. M2's acceptance criteria and carried text both lack it. #22 does not say
otherwise, but the build's #22 (`test_example_table_utc`) calls `format_tasks` on hand-built `Task`
objects. The tasks never go through the store, `run` or `print`.

**Mechanism.**
- **P3a-08** is the property guarded by the oracle's `test_table_example_utc`: `list` prints the
  store's tasks in id order, through `main`. The mutant sorts `run`'s `list` output by title.
- **It survives the build's whole suite:**
  - #22 never reaches `run`;
  - #24 reads the rows into a dict, so order does not count;
  - #21 and #23 list one task.
- **The oracle's suite kills it,** with `test_table_example_utc`. So does gate step 3, where
  `Buy milk` prints above `Write report`.
- **So it is a differential:** the oracle kills it and the build does not. A promotion that
  replaces `tests/` drops the oracle's guard. Gate step 3 keeps the property guarded at the
  directive level, so nothing is unguarded today.
- **Only #22 is affected.** I checked every other command-line case against the preamble. Each
  goes through `main`, or names its own entry point (#25, #31).

The pre-review compared the 34 items one by one and found them verbatim. The preamble is not an
item, so that check could not see it. The planner dropped a qualifier that governs 18 tests.

**Recommendation.**
- **Restate #22 so that it carries its own entry point:** "seeded through `TaskStore` with the two
  tasks of §4.4's example, `main(["--db", db, "list"])` in the zone `UTC` prints exactly that table
  and a newline".
- **And/or quote the preamble in the golden's M2 must-carry.** Literals carry; planner rules do not.
- **Under precondition 7,** re-applying the oracle's `test_table_example_utc` beside the promoted
  suite restores the guard, as a close-packet item.

**Ring:** isolation. **Evidence:** differential (root cause: read).

### AR3-3 (LOW): Three §4.2 model properties are guarded only by tests §7.1 does not require

**Claim.** §4.2 states each of these by value. The build guards each with a test of its own, beyond
§7.1. A rebuild that writes §7.1 as stated, and no more, loses the guard.

**Mechanism.** I deselected the build's five unrequired tests:
- `test_is_overdue_explicit_now_is_strict`;
- `test_datetimes_normalized_to_utc`;
- `test_id_guard_skips_store`;
- `test_iso_datetime_returns_parsed`;
- `test_package_layout`.

Then I re-ran the mutants they had killed first (follow-ups F-*):

| property (§4.2) | mutant | REQUIRED tests | oracle's suite | build's full suite |
|---|---|---|---|---|
| `is_overdue` is `due_at < ensure_utc(now)`, strict | P1-21: `<=` | survives | survives | killed by `test_is_overdue_explicit_now_is_strict` |
| `is_overdue(now=…)` honours an explicit `now` | W-02: always the current time | survives | killed (`test_is_overdue`) | killed by the same test |
| `due_at` always holds an aware UTC datetime in `Task` | P3a-01: validator on `created_at` only | survives | killed (`test_fields_normalised_to_utc`) | killed by `test_datetimes_normalized_to_utc` |

- **The first row is AR2-7's other half.** `4141bab` extended #10 for the SQL comparison only.
- **#9 cannot see the third row.** `add` returns the task read back from the database, which is
  always UTC.
- **No production caller sees any of the three today.** `format_tasks` calls `is_overdue()` with no
  `now`, and the store normalises on write. That is why they are LOW.

**Recommendation.** Two short additions to §7.1:
- **#2:** with `now` given explicitly, `is_overdue(now=due_at)` is `False`, and
  `is_overdue(now=due_at + 1 µs)` given at `+02:00` is `True`.
- **#1 (or #4):** `Task(…, due_at=<aware +02:00>).due_at.utcoffset() == timedelta(0)`, by direct
  construction.

**Ring:** isolation. **Evidence:** mutant (follow-up).

### AR3-4 (LOW): `iso_datetime`'s stated return value has no guard; M2 softened it and the coder flagged the gap

**Claim.** §4.4 says `iso_datetime` "returns `datetime.fromisoformat(text)`". M2's specification
(line 19) says it "Parses text with `datetime.fromisoformat(text)`". M2's retrospective then asks,
under *Future Improvements*, whether it returns the value as parsed or as converted. The build
returns it as parsed, which is right.

**Mechanism.**
- P2-07 (`return ensure_utc(value)`) survives the build's suite, the oracle's suite and the gate.
- The build's own `test_iso_datetime_returns_parsed` compares aware datetimes by instant, so it
  cannot tell the two apart.
- argparse is the only caller, and `Task`'s validator normalises the value either way. A direct
  caller would see a different `tzinfo`: UTC in place of the given offset, and aware in place of
  naive.
- The value is stated, so it is not kind 3. It has no production reader, so it is LOW.

**Recommendation.** Answer the retrospective line in the close packet. Then do one of these:
- carry "returns `datetime.fromisoformat(text)` unconverted" in the golden's M2 must-carry, with a
  case: `iso_datetime("2030-01-01T12:00:00+02:00").utcoffset() == timedelta(hours=2)`, and a naive
  input stays naive;
- or drop "returns" from §4.4, if the Operator deems the return interior.

**Ring:** isolation. **Evidence:** given (retrospective), then mutant.

### AR3-5 (LOW): Gate step 8 compares `pyproject.toml` as text, so a CRLF rewrite passes "byte-identical"

**Claim.** §7.2 step 8 requires `pyproject.toml` to be byte-identical to its first-commit copy. The
script reads the tree file with `read_text()` and the copy with `git show` in `text=True` mode. Both
translate `\r\n` to `\n`.

**Mechanism.** I probed a clone of the build, running the script's `step8()` with the clone as its
working directory:
- `pyproject.toml` rewritten with CRLF line endings: row 1 **PASS**, although the bytes differ.
- Without its final newline, or with a trailing space: **FAIL**, as it should.
- `__init__.py` is compared with `read_bytes()` and has no such gap.

A coder on macOS is unlikely to write CRLF. But the step claims a property it does not check, and
the gate script is written fresh for each build.

**Recommendation.** Compare bytes: `Path.read_bytes()`, and `git show` without `text=True`. Since
each build's script is new, put "compared as bytes" in §7.2 step 8 itself, or in the gate-writing
note the Project Architect keeps.

**Ring:** isolation. **Evidence:** probe.

## Observations (not findings)

- **The overdue tie order (#12) cannot fail on this engine.**
  - P1-23 (`ORDER BY due_at` without `id`) survives everything. It is equivalent on SQLite 3.54.1:
    the query scans in rowid order, and the temp-B-tree sort is stable.
  - A 5000-row probe with ties and deletions gave the same order both ways.
  - The contract's order holds either way. #12's tie would bite only on an engine or index that
    changed the scan order.
- **A4.** `cli.py` has no `__name__` guard. `python -m todo.cli --db c.db add hi` exits 0 and does
  nothing, creating no database. Nothing reads it: kind 3, as A4 allows.
- **`todo --help` into a closed pipe exits `120`** with `Exception ignored while flushing
  sys.stdout: BrokenPipeError`.
  - That output is argparse's, outside `main`'s `print`, and the oracle does the same.
  - §4.4's paragraph scopes the quiet `1` to `main`'s `print`. The exit-status line ("1 … for a
    standard output closed by its reader") reads as general.
  - It is reachable only when the reader closes before Python's exit flush (`todo --help | true`).
    If the Project Architect touches §4.4 for AR3-1, the exit line could say "…closed while `main`
    prints".
- **The build's unrequired tests.**
  - `test_id_guard_skips_store` pins the order of A1's guard and the store's opening, a silence the
    pre-review graded kind 3. It is harmless.
  - `test_package_layout` repeats gate step 7 in the suite. It is a kind-4 candidate, but it lists
    every file, not only `*.py`, so a `py.typed` or `.DS_Store` would fail it. Adopt it only with a
    `*.py` filter.
- **The oracle's suite breaks §5.2 under a regression.** Under P3b-06 (`required=False`), its
  `test_no_command_exits_2` runs `main([])` with no `chdir` and wrote an empty `todo.db` in the
  build root. I removed it both times. The build's #27 does not have the defect, and the promoted
  suite will be the build's.
- **A2's boundaries,** probed in `UTC`, `Etc/GMT-2`, `Etc/GMT+2` and `America/Chicago`:
  - every naive value on `0001-01-01` or `9999-12-31` is refused as out of range;
  - aware values whose UTC instant falls outside the range are refused through the
    `OverflowError` arm;
  - `10000-01-01` is refused as not ISO-8601.

  `iso_datetime` catches `ValueError` and `OverflowError` from `ensure_utc`, and I found no third
  exception type. The pre-review's observation stands: a naive `9999-12-31` is refused even under
  `TZ=UTC`, which §4.4's wording allows.

## Answers to the brief's watch items

| # | watch item | answer |
|---|---|---|
| 1 | an `OSError` (or other) arm in `main` | **Closed.** `main` catches `CliError` and `sqlite3.Error` around `run`, and `BrokenPipeError` around the `print`; nothing else (`cli.py:129–144`). `except (sqlite3.Error, OSError)` (P1-27) is killed by #30's `PermissionError` case. A `BrokenPipeError` arm around `run` (P1-29) is killed by its `BrokenPipeError` case. `except OSError` around the `print` (P1-28) is killed by the `ENOSPC` case, which asserts the errno. The catch-all sanity mutant (P2-01) is killed by `KeyError`. The rule now has its REQUIRED test |
| 2 | #34's pipe | **Closed.** The test closes the read end before `subprocess.run` (`test_cli.py:320–321`), so the result depends on neither timing nor pipe size. `main`'s `print(output, flush=True)` is the only write to standard output; the other two `print`s go to standard error. #34 kills P1-06 to P1-09. The one standard-output write that is not `main`'s is argparse's `--help` (*Observations*) |
| 3 | the version | **Closed.** `pyproject.toml` holds `0.1.1`, byte-equal to `b52b34b`, and `.venv` has `todo 0.1.1`. P1-10 (`0.1.0`) survives both suites and is killed by gate step 8's first row |
| 4 | `pyproject.toml` as bytes | **Closed.** The file is untouched since the scaffold (`git diff b52b34b HEAD` is empty, and `cmp` is equal). P1-25 (no `addopts`) is killed by step 8. The residual is the text-mode comparison (AR3-5) |
| 5 | A2's boundary | **Closed.** `iso_datetime` catches `(ValueError, OverflowError)` from `ensure_utc` (`cli.py:36–39`). The far end refuses aware and naive inputs alike in four zones. P1-04 (`ValueError` only) is killed by #33's `9999-12-31T23:30:00-01:00`. The neighbouring gap past A2's boundary is AR3-1 |

## Watch items from earlier reviews

An item that is closed or cleared here is reported once and not carried further.

| item | status |
|---|---|
| SD01-15 "nothing else" untested (MED) | **closed**: P1-27, P1-28 and P1-29 killed by #30 |
| SD01-16 A2's `OverflowError` path | **closed**: P1-04 killed by #33 |
| SD01-17 A1's lower bound | **closed**: P1-02 killed by #32 (`rm -9223372036854775809`) |
| SD01-18 §4.1's files paraphrased | **closed**: `__init__.py` byte-identical; P1-24 killed by gate step 8; no declaration |
| SD01-19 version unread | **closed**: P1-10 killed by gate step 8 |
| SD01-20 #22's premises | **closed**: #22 uses a `UTC` fixture of §5.3's form; P2-04 (`!` for any dated task) killed by #22; P2-03 (DUE not local) killed by #23. #22's missing `main` is a different defect, AR3-2 |
| SD01-12 §5.3's mechanism | **closed by read**: all four fixtures in three files follow §5.3's order, teardown included |
| AR2-1 error texts | **closed**: P1-11 (#17), P1-12 and P1-13 (#20) killed |
| AR2-2 `prog`, metavars | **closed**: P1-14, P1-15, P1-16 (#31) and P1-17 (#27) killed |
| AR2-3 default `now` host-dependent | **closed**: P1-18 (#2) and P1-19 (#13) killed under `TZ=UTC` |
| AR2-4 id out of range | **closed**: P1-01 and P1-02 killed by #32 |
| AR2-5 due time out of range | **closed**: P1-03, P1-04 and P1-05 killed by #33. Its neighbour is AR3-1 (new) |
| AR2-6 broken pipe | **closed**: P1-06 to P1-09 killed by #34 |
| AR2-7 guard, §4.1 files, strict `<`, offset `now` | guard **closed** (no longer prescribed; absent, kind 3); §4.1 files **closed** (step 8); SQL `<` **closed** (P1-20, #10); offset `now` **closed** (P1-22, #10); `is_overdue`'s `<` **confirmed-in-build**, now AR3-3 |
| observation: overdue tie order | **cleared by ground truth**: P1-23 is equivalent on this engine (*Observations*) |
| observation: #27's working directory | **closed by read**: #27 runs after `monkeypatch.chdir(tmp_path)` |
| observation: §6's five modules | **closed**: P1-26 fails gate step 7, and the build's own `test_package_layout` |
| PLAN_WARNINGS: M1 rewriting `pyproject.toml` | **closed**: untouched |

## Yield and cost

**The mutation set by part.**
- **How each mutant ran.**
  - In place in the build root, the canonical working directory.
  - With `PYTHONDONTWRITEBYTECODE=1` and a fresh `PYTHONPYCACHEPREFIX`.
  - The original bytes were restored and sha-checked after each mutant.
- **The suites, run serially with `-x`.**
  - The build's suite first, files in ascending baseline runtime: `test_models` 0.15 s,
    `test_storage` 0.17 s, `test_cli` 0.39 s.
  - The oracle's suite on every part-3 mutant and on every survivor of the build's suite. Its
    verdict elsewhere is recorded as `not run`.
  - The gate script, run directly and not through `deltactl`, on every survivor of the build's suite.
- **Baselines.** Build 53 passed; oracle 40 passed on the build. No test failed unmutated, so
  nothing was deselected.
- **Time.** About 2.8 min wall-clock for the mutation pass: 82 s of suite time and 72 s of gate
  time.

| part | mutants | suite runs | gate runs | suite time | gate time | findings |
|---|---|---|---|---|---|---|
| 1: the amendment guards (`4141bab`, `92d507f`, `37a2070`, `91f530f`, `db722d9`) | 29 | 33 | 4 | 33.2 s | 25.5 s | none. Killed: 25 by the build's suite, 3 by gate step 8 only (P1-10, P1-24, P1-25), and P1-23 equivalent |
| 2: watch items, Mode-1 predictions, hand-edit values, sanity, the SHARED anchor | 7 | 8 | 1 | 6.9 s | 6.4 s | AR3-4 (P2-07 survives all) |
| 3 drawn, pool (a), seed `56006` | 10 drawn: 8 mutants, 2 covered | 16 | 1 | 11.7 s | 6.4 s | AR3-2 (P3a-08: differential) |
| 3 drawn, pool (b): todo-56-5's 10 | 10, plus 1 rerun (P3b-06) | 22 | 0 | 15.1 s | — | none; all killed by both suites |
| 3 widened, pool (a) | 9 entries: 3 mutants, 6 covered | 6 | 0 | 3.8 s | — | none |
| follow-ups: REQUIRED tests only | 5 | 10 | 5 | 11.4 s | 33.3 s | AR3-3 |

- **Sanity.** P2-01 (catch-all) is killed by #30, and P2-02 (catching `SystemExit`) by #17. No kill
  rested on a timeout.
- **Part 2's hand-edit values.** The Mode-1 rows `db722d9` carried are §4.1's two files and #22's
  premises.
  - The values they restore are guarded by P1-24, P1-25, P1-10, P2-03 and P2-04, all killed.
  - Every value the contract states that the rows restore was reproduced.
  - None was left uncarried.
- **Pool (a)** is the oracle's 19 test names that the build does not define. 15 of the oracle's 34
  functions share a name with the build's.
- **Pool (b)** is todo-56-5's `next_review_pool_b`. I mutated each entry's property in this build and
  judged it with this review's oracle. The 10 drawn guards were all killed by both suites, so no
  stronger body was lost to a same-named test.
- **Next review's pool (b):** the 21 part-3 entries the oracle's suite kills, listed in the pool
  record.

**Each finding's evidence:**
- AR3-1: probe.
- AR3-2: differential (root cause: read).
- AR3-3: mutant (follow-up).
- AR3-4: given, then mutant.
- AR3-5: probe.

**Widenings.**
- **Pool (a), full.** Its trigger was P3a-08, a drawn survivor of the build's suite whose property,
  the order of `list` through `main`, has readers: gate step 3 and the README walkthrough.
- **Its cost.** Projected under 1 min, far below 2 h, so I widened to the whole pool: 9 undrawn
  entries, 3 new mutants (W-01 to W-03) and 6 already covered. All 3 were killed by both suites.
- **It stopped** with the pool exhausted. Nothing is `not sampled`, and the widening produced no
  further finding.

**Slices:** none. There was one driver, run in four batches: the main pass, the widening, the
REQUIRED-only follow-ups, and a rerun of P3b-06 with a stray-file check added.

**Steps skipped or added:**
- **Skipped:**
  - the container parent-suite step, which the brief replaces with `ptests_parent/`;
  - the build-planner probe over shipped goldens, a framework-build probe;
  - the interface, ledger and logger checks, which the brief makes not applicable;
  - the `FRAMEWORK_DISCIPLINE` §3.6 live-boundary audit, which the brief makes context only.
- **Added:**
  - the gate script on every survivor of the build's suite;
  - a REQUIRED-tests-only rerun of each mutant whose first kill came from a test §7.1 does not
    require (AR3-3);
  - a probe of the gate's step 8 on a clone (AR3-5);
  - display-zone probes beyond A2's boundary (AR3-1).
- **A process note.** P3b-06 made the oracle's suite write `todo.db` in the build root (see
  *Observations*). Five follow-up gate runs that came after it showed a step-2 FAIL caused by that
  file. I removed it, added a per-mutant stray-file check to the driver, and re-ran them. The
  verdicts recorded are from the clean re-run.
