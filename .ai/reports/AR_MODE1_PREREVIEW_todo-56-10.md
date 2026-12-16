# Adversarial Review, Mode 1 (pre-build): todo-56-10

**Build:** `todo-56-10`, the fifth build of `todo` to run, to be released as v0.1.4. It implements
SD-01 Todo CLI as amended at `6d90912` and `cbf4423`. It was planned at satellite commit `cbf4423`
(plan commit `f540bf5`). There is no hand edit, so the plan source is `cbf4423`. 2 milestones.

**Read:**
- the brief `REVIEW_BRIEF_todo-56-10.md` and `PLAN_WARNINGS_todo-56-10.md`;
- SD-01's front door, contract and golden at `HEAD`, and the diff of `cbf4423`;
- `AR_MODE1_PREREVIEW_todo-56-9.md`, whose three findings `cbf4423` amends;
- the build's `MILESTONE_1.md`, `MILESTONE_2.md`, `MILESTONE_PLAN_SD_01_Todo_CLI.md` and
  `.ai/synthesis/INDEX.md`, with the two milestone prompts outlined and searched;
- the oracle (`todo-56-8`): this repository's `src/todo/storage.py`, `__main__.py`, the test names of
  `tests/test_storage.py`, and `README.md`;
- `aiosqlite/core.py` as installed in the build's `.venv` (0.22.1);
- the build tree's `pyproject.toml`, git log, working tree and `.ai/source_root`.

**Probes** ran host-direct with the build's `.venv/bin/python` (Python 3.15.2, SQLite 3.54.1, macOS
arm64), with standard input from `/dev/null` and a timeout on every run. No code of the build exists
yet, so each probe ran on a **scratch copy of the oracle's `src/todo/`**, put ahead of the
editable install on `PYTHONPATH`. The copies:

| copy | `__aenter__` |
|---|---|
| C | the oracle, unchanged: `await aiosqlite.connect(...)`; on an init failure, `except BaseException`: close and re-raise; no join |
| C1 | M1's "Thread Cleanup Guarantee" read literally: `conn = aiosqlite.connect(...)`, then one `try` over `await conn`, the schema and the commit; `except BaseException`: `await conn.close()`, `await asyncio.to_thread(conn._thread.join, 5)`, `raise` |
| C1E | C1 with `except Exception` |

The scripts are in the session scratchpad (`m1r/`): `probe16.py`, `sigint.py` and
`probecancel.py`. They are prototypes for prediction, not Mode-2 mutants. Nothing in the build or
in this repository was changed apart from this report.

## Summary

The plan carries SD-01 as amended. All three amendments of `cbf4423` reach it:
- SD01-24: M1's "Thread Cleanup Guarantee" (line 85) now closes first, then joins, then
  re-raises, over the open, the schema and the commit. #16's second clause is in AC16 verbatim.
- SD01-25: the pin `aiosqlite>=0.22` is in M1 and in the tree.
- SD01-26: M2 states `__main__.py`'s five lines one by one.

§7.1's 34 tests are M1's and M2's acceptance criteria. None of the eight restatements narrows what
§7.1 asserts. `pyproject.toml` holds `0.1.4` and is byte-identical in three places: the build's
working tree, its first commit and this repository's copy. With the version line masked, it is
byte-identical to §4.1's block.

There is one new finding, LOW, and four observations.

- **SD01-27 (LOW): §4.3 never says which exceptions the failure handler catches, and an
  `except Exception` handler passes every REQUIRED test and gate step.** On a cancellation during
  the open or the init, that handler is skipped. This happens, for example, when the user presses
  Ctrl-C while `todo` waits on a locked database. The worker thread then outlives the loop, and the
  "Event loop is closed" thread traceback that C1 exists to remove comes back. Probes on this host:
  3 of 3 for the cancellation, 2 of 2 for the Ctrl-C. The oracle catches `BaseException`, and the
  brief asks Mode 2 to check it, but neither the contract nor the plan states it.

**Behavior-axis verdict (predictive): findings.** One LOW (SD01-27). It does not block the build:
Mode 2 can grade the handler against the oracle (kind 2) with the probe below as evidence. The
three amendments of `cbf4423` are carried in full.

## The plan's warnings

### Do the restated criteria narrow §7.1?

**No.** I re-ran the comparison by script: each criterion against its §7.1 item, with the bold
labels removed and whitespace collapsed. Every M2 label names the right number. It agrees with the
record: 26 verbatim and eight restated.

| §7.1 | where | restatement | narrows? |
|---|---|---|---|
| #19, #33 | M2 AC3, AC17 | a full stop after `` `No tasks.` ``, outside the backticks | no |
| #24, #26, #30, #32, #33 | M2 AC8, AC10, AC14, AC16, AC17 | a serial comma before the last value of a list | no: no listed value is merged or dropped |
| #31 | M2 AC15 | a colon for the comma after "in the environment", and two serial commas | no |
| #23 | M2 AC7 | adds "(`Etc/GMT-2`)" after "the fixed zone" | no. That is §5.3's fixed zone |
| #22 | M2 AC6 | writes out §4.4's table in a fenced block in place of "§4.4's example table" | no. Its three lines, with the four-space list indent removed, are byte-identical to §4.4's block (`diff`) |

## Answers to the brief's watch items (predictive)

1. **C1's handler.** M1 line 85, read literally, gives one handler over the open, the schema and
   the commit. It closes, then joins off the loop with a finite timeout
   (`await asyncio.to_thread(connection._thread.join, 5)`), then re-raises. Copy C1 is that
   reading. It passes both #16 clauses (3 of 3), and the `not a database\n` file is unchanged
   afterwards. Two gaps remain:
   - **The class it catches** is stated nowhere: SD01-27.
   - **Whether the original error propagates** is stated only as "then re-raise the exception".
     `close()` and the join could each raise in its place. For neither did I find an input that
     makes it raise on 0.22.1:
     - `close()` returns at once when `_connection is None`, so after a failed open;
     - after an init failure, `close()` runs `sqlite3.Connection.close()` on the worker;
     - the thread is always started, because `Connection.__await__` starts it before `_connect`
       runs.

   **#16's and gate step 4's verdicts on the part-1 mutants, predicted.** The sources are the
   architect's prototypes in the brief, the todo-56-9 prototypes, and C1/C1E here:

   | mutant | #16 clause 1 (slowed, `nope/x.db`) | #16 clause 2 (`bad.db`) | gate step 4, `notes.txt` row |
   |---|---|---|---|
   | no join | **kills** (the promoted code fails it) | passes (20 of 20 on the promoted code) | passes: exit 1 at once |
   | `join(0)` | **kills** (3 of 3 in todo-56-9) | passes, as with no join | passes |
   | join without a close | passes | **kills**: the 5 s join times out with the worker alive | **kills**: never exits, killed at 15 s |
   | no close on an init failure (join kept) | passes | **kills**: same as the row above | **kills** |
   | no handler on the init path | passes | **kills**: the thread is alive | **kills**: never exits |
   | blocking `join(5)` on the loop | passes | passes | passes: **survives** (O-1) |
   | `except Exception` (SD01-27) | passes | passes (3 of 3, C1E) | passes: **survives** |

   On the path #16 forces, "join without a close" and "no close on an init failure" are the same
   mutant. On a failed open, `close()` returns at once, so the close does nothing there.
2. **#16's two clauses fail independently?** For Mode 2 to run. Two facts bear on it:
   - The clause-1 patch cannot set `get` on the queue. In aiosqlite 0.22.1 the queue is a
     `queue.SimpleQueue`, and its `get` attribute is read-only, so the test has to wrap the queue
     in a proxy before it reaches `_connection_worker_thread`.
   - A patch that raises inside the worker kills the thread before it serves the open, and
     `await conn` then waits forever. My first probe did exactly this and hung until its timeout.
     In the suite, `--timeout=20` turns such a hang into a failure. It would not leave a stray
     thread behind for clause 2.

   Mode 2 should also check that the patch is undone in a `finally`, or through `monkeypatch`.
3. **`notes.txt` byte for byte.** C1 and C1E left the 15-byte file unchanged, 3 of 3 each
   (`probe16.py`, `bad.db`). SQLite raises `file is not a database` at `execute(SCHEMA)` and writes nothing.
4. **C2.** `pyproject.toml` asks `aiosqlite>=0.22`, in the working tree and in the first commit
   `0ef4872`. The `.venv` holds 0.22.1.
5. **Linux.** For Mode 2, and optional.
6. **#18, `__main__.py` and the version.**
   - M2 AC2 is #18 verbatim. M2 defines `class CliError(Exception)`, and the carried must-carry
     asks for a REQUIRED subclass test.
   - M2 lists `__main__.py`'s five lines one by one. §4.5's block, with its four-space indent
     removed, is byte-identical to the oracle's `__main__.py`: its blank lines carry no trailing
     spaces (`od -c`). So gate step 8's new comparison can be met.
   - The version is `0.1.4`, as item 4 shows for the file.

## Checks that came back clean

- **Plan provenance.**
  - `f540bf5` carries `Source-Commit: cbf4423…`.
  - The contract and golden at `HEAD` equal those at `cbf4423`, and `fffaf08` touches only reports.
  - `MILESTONE_PLAN_SD_01_Todo_CLI.md` is byte-identical to the golden.
  - The build's working tree is clean. Its `src/` holds only `.gitkeep` and the egg-info.
- **Carried text.** Each milestone's `## Carried from the directive` section holds its golden item,
  with the new must-carries: M1's close-then-join rule with both #16 properties, and M2's
  `__main__.py` lines.
- **§7.1 reaches its owners.** 34 items and 34 criteria (M1 16, M2 18), in order. Every value of
  #16's new clause reaches AC16 verbatim: `not a database\n`, `sqlite3.DatabaseError`, `bad.db` and
  "no thread but the main thread".
- **Synthesized text never narrower than carried, on the amended surfaces.**
  - M1 line 85 names the open, the schema and the commit, then close, join and re-raise, in the
    carried order. Its binary prohibition (line 129) matches.
  - M1 drops §4.3's parenthesis "which returns at once when the open itself failed". Without it, a
    coder may doubt that closing a connection that never opened is safe. It is safe: C1 does it on
    every failed open, and #16 clause 1 passes.
  - M1 does not name `aiosqlite.connect`. But the handler needs a reference to the connection after
    a failed `await`. Without one, clause 1 fails, so the build has to split `connect` from the
    `await`.
- **The README.** Its exit-status line, `1` for "an unusable database file", matches C1's result on
  both new paths. It names no aiosqlite version, and pip resolves the pin. Nothing in the plan
  contradicts a README claim.
- **Hand edits.** None in this plan, and none in todo-56-8's, so none can recur.

## Findings: SD-01 Todo CLI

### SD01-27 (LOW): the failure handler's exception class is unstated, and `except Exception` survives every guard

**Claim.**
- **The contract.** §4.3 says that "when opening the connection, executing the schema or committing
  fails", `__aenter__` closes, joins and re-raises. It does not say whether a cancellation counts
  as such a failure. The golden's must-carry and M1 line 85 say the same, and no line names
  `BaseException`.
- **The oracle** catches `BaseException` on the init path (`src/todo/storage.py`, `__aenter__`).
- **The brief** asks Mode 2 to check that the handler catches `BaseException`, but no contract line
  backs that check.
- **No REQUIRED test or gate step** raises anything but an `sqlite3.Error` inside `__aenter__`.

**Mechanism.** The coder writes M1 line 85 with the habitual `except Exception:`.
- **#16 and the gate pass.** Both #16 clauses pass, 3 of 3 with copy C1E, and so does gate step 4.
- **A cancellation skips the handler.** When the user presses Ctrl-C while the open or the schema is
  waiting, `asyncio.run` cancels the task and `CancelledError` reaches `__aenter__`. It is not an
  `Exception`, so the handler is skipped: no close and no join. The worker thread outlives the loop,
  then tries to deliver its result to the closed loop, and prints a second traceback.
  - A realistic trigger is a database that another process holds locked. `execute(SCHEMA)` then
    waits up to SQLite's 5 s busy timeout.
- **Probe of that case** (`sigint.py`). Another process holds `BEGIN EXCLUSIVE`, then
  `python -m todo --db l.db list` is sent SIGINT after 1 s. All three copies exit about 4.5 s
  later, on signal 2:
  - C and C1 print the expected 36-line `KeyboardInterrupt` traceback, 2 of 2 each;
  - C1E prints 60 lines, which add `Exception in thread … RuntimeError: Event loop is closed`, 2 of 2.
- **Probe of a cancellation in-process** (`probecancel.py`), with the worker slowed as in #16
  clause 1. A task running `async with TaskStore(<tmp>/x.db)` is cancelled after `0.05` s.
  - C and C1 raise `CancelledError` and leave only the main thread, 3 of 3 each.
  - C1E leaves the worker thread alive, and prints the same thread traceback, 3 of 3.

**Grade.** This is a silence, graded against the oracle. It is kind 2: the property that the worker
never outlives the loop matters, while its wording is free. The symptom is the one C1 was amended
to remove, on a different path. LOW, because it needs an interrupt during a slow open, and a Ctrl-C
already prints a traceback.

**Recommendation** (the Operator decides).
- **(a) Pin it now.** Amend §4.3: "When opening the connection, executing the schema or committing
  raises any exception, `BaseException` included, …". Add a third clause to #16, keeping 34
  items: "with the worker slowed as above, a task running
  `async with TaskStore(<tmp_path>/x.db)` that is cancelled after `0.05` s raises
  `asyncio.CancelledError`, and when it has raised, no thread but the main thread is alive". By
  probe, this property kills `except Exception` and passes the oracle and C1. Carry it in the
  golden's must-carry and re-plan. `pyproject.toml` does not change, so the build need not be
  re-initialized.
- **(b) Build as planned.** Mode 2 then reads the handler's class, grades `except Exception` as a
  kind-2 divergence from the oracle, and runs `probecancel.py`'s property as the evidence. This is
  enough for a LOW. The amendment would then go in at the close.

## Observations (not findings)

- **O-1 (carried from todo-56-9): "joined off the event loop" still has no guard.** A blocking
  `conn._thread.join(5)` on the loop passes every REQUIRED test and gate step. In this one-task CLI
  nothing outside the process changes. A build that blocks the loop still departs from a value
  §4.3 states, so Mode 2 reads the handler.
- **O-2: the join on the init path is not pinned, and need not be.** Consider a build that joins
  only after a failed open, and on an init failure closes without joining. It passes #16 clause 2
  (the promoted code does, 20 of 20) and gate step 4. The reason is that `close()` awaits the stop
  item's future, so the worker has nothing left to deliver to the loop. That build departs from
  §4.3's wording but changes no outcome. If Mode 2 sees it, report it as a departure from a stated
  value, not as a defect.
- **O-3: M2 line 91 hard-codes `Etc/GMT-2` in its fixture.** It says that "tests requiring timezone
  manipulation must use" the fixture with `TZ` set to `Etc/GMT-2`. #22 needs `UTC`, and the carried
  text says `TZ, …`. A coder who follows line 91 for #22 gets `19:00` in place of `17:00`, so #22
  fails visibly. The narrowing cannot pass silently.
- **O-4: the clause-1 patch's wrapper is test machinery that Mode 2 should read.** See watch item 2:
  `SimpleQueue.get` cannot be set. Check that the wrapper serves the first item without a pause and
  pauses on each later one. A wrapper that pauses on every item still passes the clause. A
  wrapper that never pauses lets "no join" survive, so the clause would then be hollow.

## Predictions for Mode 2

- **Amendable declarations:** none expected. M1 line 85 now matches the carried text. A
  declaration may name the queue wrapper (O-4) or the handler's class (SD01-27). Follow either into
  the code.
- **Mutants.** Part 1 is the brief's list, predicted in watch item 1. Part 2 adds the values this
  review names:

| part | mutant | guard | predicted |
|---|---|---|---|
| 1 | no join | #16 clause 1 | killed |
| 1 | `join(0)` | #16 clause 1 | killed |
| 1 | join without a close | #16 clause 2; gate step 4 `notes.txt` | killed by both |
| 1 | no close on an init failure | #16 clause 2; gate step 4 `notes.txt` | killed by both |
| 1 | no handler on the init path | #16 clause 2; gate step 4 `notes.txt` | killed by both |
| 1 | blocking join on the loop | none | **survives** (O-1) |
| 1 | `CliError(BaseException)` | #18 | killed, if the test asserts `issubclass(CliError, Exception)` |
| 1 | `__main__.py` changed (a docstring or a `__name__` guard) | gate step 8 | killed by the gate. No REQUIRED test sees it |
| 2 | `except Exception` in `__aenter__` | none (unless (a)) | **survives**. Probe with `probecancel.py`'s property |
| 2 | the clause-1 wrapper never pauses | — | makes "no join" survive. Read the wrapper (O-4) |

## Watch items carried forward

| item | status |
|---|---|
| SD01-27, the handler's class (new) | still-predicted. Closes by (a). Under (b), Mode 2 grades it |
| SD01-24, the init-failure hang | cleared at the contract layer: §4.3, #16 clause 2, gate step 4's row and the golden, all amended at `cbf4423`, and all in M1. Mode 2 proves it with part 1's join-without-close and no-handler mutants |
| SD01-25, the pin | cleared at the contract layer: `aiosqlite>=0.22` in §4.1, in the tree and in the first commit. Mode 2's optional probe is watch item 4 |
| SD01-26, `__main__.py` | cleared at the contract layer: gate step 8 and the golden's must-carry. M2 lists the five lines. The gate proves it |
| AR5-1 (C1) and AR5-2 (#18), amended at `6d90912` | cleared at the contract layer. Mode 2 proves them in part 1 |
| O-1, the blocking join (todo-56-9) | still an observation. Mode 2 reads the handler |

**Behavior-axis verdict (predictive): findings.** One LOW (SD01-27). Apart from it, the plan
carries SD-01 as amended at `6d90912` and `cbf4423` in full.
