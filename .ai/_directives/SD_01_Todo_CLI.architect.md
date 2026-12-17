# SD-01 Todo CLI — history

No code reads this file. It holds the directive's history and the reasons behind its rules.

## 2026-12-15 — First draft: the capture of `v0-one-shot`

The directive captures the code tagged `v0-one-shot` (commit `824ad03`): every observable behaviour
of that code is prescribed, so that a build from this directive reproduces it. Captured by reading
`src/todo/` and `tests/` at that commit, and by running the README walkthrough and the error paths
against the installed `todo` command with `TZ=UTC`. The README's walkthrough matched the code byte
for byte, and the suite passed 22 of 22.

### Where the draft departs from `v0-one-shot`

| # | Change | Why |
|---|---|---|
| D1 | `build_parser()` becomes `parse_arguments(argv) -> Namespace` | The coding persona requires the `parse_arguments` / `main(argv)` pair; a directive that kept `build_parser` would contradict the persona every build runs. |
| D2 | The `test` extra becomes `dev`, and gains `pytest-timeout>=2`; pytest runs with `--timeout=20` | `deltactl init` installs `.[dev]` for a host-direct build; the persona's subprocess timeouts assume pytest's `--timeout`. The pytest configuration sits in `pyproject.toml`, so the build template need not carry one. |
| D3 | A title that is empty after stripping whitespace is rejected, with the same error line and exit status `1` as an empty title; a valid title is still stored unstripped | Found while writing the contract: `Field(min_length=1)` accepted `"   "`, and `todo add "   "` added a task with a blank title (exit `0`, `Added task 3:    `). The README calls a title "non-empty", and a blank one is never wanted. The Operator chose rejection over capturing the one-shot behaviour. |
| D4 | `__version__` reads the installed distribution's version | The version is the architect's, in `pyproject.toml`; a literal in `__init__.py` would need a build for every version bump. |
| D5 | `Task` tests move to `tests/test_models.py` | One test file per module (§2). |
| D6 | The `python -m todo` test gets `cwd=tmp_path` and `timeout=10` | The persona's subprocess rules; the one-shot test had neither. |

The Operator decided all six on 2026-12-15: D1, D2 and D4 as drafted, D3 as rejection, D5 and D6
accepted.

### Reasons behind the rules

*   **Six fractional digits in stored datetimes (§4.3, §6).** The overdue filter compares stored
    text with `now`'s text in SQL, so both must be written in one form. Mixed forms misorder at
    equal instants: a stored `…:00+00:00` sorts before a `now` of `…:00.000000+00:00`, so a task due
    exactly now would be listed as overdue. The six-digit form is the one v0 wrote, so databases
    made by v0 keep working. The raw-column test (§7.1 #11) holds the form; the test of due times
    with and without milliseconds (#10) holds only that the fraction is never dropped.
    *Corrected 2026-12-15:* this entry first said that `isoformat()` text would sort out of time
    order. It does not: `+` (0x2B) sorts before `.` (0x2E), so consistent `isoformat()` text is in
    time order. Found by the todo-56-4 pre-review (SD01-3) and confirmed by hand.
*   **Validation before SQL (§4.3, §6).** The one-shot code built a throwaway `Task` before the
    insert so that an empty title never reaches the database.
*   **`main` does not catch `SystemExit` (§4.4, §6).** Exit `2` belongs to argparse; catching it
    would turn usage errors into status `1` or a second message.
*   **The gate replays the README (§7.2 step 3).** A README claim the code contradicts blocks a
    release, so the gate checks the published walkthrough literally.

## 2026-12-15 — Amendment after the todo-56-4 pre-review

The Adversarial Reviewer's pre-review of `todo-56-4` (`AR_MODE1_PREREVIEW_todo-56-4.md`) found
values the contract states that no REQUIRED test or gate step could see: a build departing from
them would have been green everywhere. Every claim was checked against the files before it was
accepted. The Operator chose to amend before building, so the first promoted code is guarded;
`todo-56-4` was planned from the unamended directive and is not built.

| finding | disposition |
|---|---|
| SD01-1 `DUE` local time never tested outside UTC | amended: §5.3's fixed zone `Etc/GMT-2`; §7.1 #23 |
| SD01-2 the `!` marker never rendered | amended: §7.1 #24 checks the `S` cell of every row kind |
| SD01-3 the stored form unguarded; §6 named #9, which does not carry it | amended: §7.1 #11 reads the raw columns; §6 names it; the reason above corrected |
| SD01-4 `.db` after close untested; exact message only in this plan | amended: §4.3 clears the connection; §7.1 #16 has three cases |
| SD01-5 naive-is-local held only by a non-UTC host; default `now` loose | amended: §7.1 #1 and #9 in the fixed zone; #13 a near-now case |
| SD01-6 column widths tested only at the example's | amended: §7.1 #25 |
| SD01-7 the persona's `default_factory` example names `created_at` | amended: §7.1 #4. Declined: editing the coding persona, the framework's copy; the test catches the habit |
| SD01-8 M2 dropped the traceback rule's scope | amended: §6 scopes it to §4.4's exit table; §7.1 #30 |
| SD01-9 "no other modules" reached no milestone | amended: the golden's M2 must-carry; §7.2 step 7 |
| SD01-10 help strings untested | amended: §7.1 #31, by presence under `COLUMNS=200`, since argparse's layout depends on the terminal width |
| prediction: the placeholder `id` in `add`'s validation | declined: interior, unobservable |
| R-1 the README names the `test` extra | fixed in the README (not a directive change) |

## 2026-12-15 — Amendment at the todo-56-5 close packet

`todo-56-5` was built from the directive as amended above, passed its gate, and was reviewed twice
(`AR_MODE1_PREREVIEW_todo-56-5.md`, `AR_MODE2_BUILDREVIEW_todo-56-5.md`). The build reproduced the
contract faithfully. The reviews found contract-stated values no test read, and three places where
the contract itself was wrong; v0 behaves the same in all three. The Operator decided each below.
The behaviour changes reach the code only through the next build.

### Behaviour decisions

*   **An id SQLite cannot hold is an id with no task (§4.4, §7.1 #32; AR2-4).** `type=int` is
    unbounded, and such an id ended in an `OverflowError` traceback, against §6's own rule that an
    unknown id is one error line. Reporting it as unknown keeps the exit table true and matches how
    `done 0` and `done -5` already behave. Rejecting it at parse time (exit 2) was the alternative.
*   **A due time `ensure_utc` cannot convert is refused while parsing (§4.4, §7.1 #33; AR2-5).** It
    used to reach the model, fail validation there, and be reported as `title must not be empty`.
    Refusing it in `iso_datetime` (exit 2, `due time out of range: '…'`) names the right argument
    and leaves the title message meaning only the title. #33 runs in the fixed zone, where
    `0001-01-01T00:30` is before year 1 in UTC, so it holds on any host.
*   **A closed standard output ends `main` quietly with `1` (§4.4, §7.1 #34; AR2-6).** `print` sat
    inside the database `try`, so `todo list | head -1` on a long list reported
    `cannot use database …: [Errno 32] Broken pipe`. No database path the reviewer or the architect
    could find raises `OSError` (SQLite raises its own errors), so the `OSError` arm's only caller
    was the case it mislabelled: it is dropped. `print(…, flush=True)` makes a closed pipe raise
    inside `main` rather than at interpreter exit, and pointing standard output at the null device
    stops Python's second, failing flush from printing `Exception ignored`, the recipe in Python's
    own documentation on `SIGPIPE`. #34's pipe has its read end closed before the run, so the result
    does not depend on timing or on the host's pipe size.
*   **`cli.py`'s `if __name__ == "__main__"` line is no longer prescribed (§4.5; AR2-7).** Nothing
    calls `python -m todo.cli`; `python -m todo` is the entry point, through `__main__.py`. A
    prescription with no reader and no test is not kept.

### Tests tightened, with no change in behaviour

| finding | amendment |
|---|---|
| AR2-1 / SD01-11 error texts checked by prefix | #17 checks the whole `--due` message; #20 checks the prefix through `{path!r}: `, not SQLite's wording; the golden asserts by equality only the two lines without `{exc}` |
| AR2-2 / SD01-10 `prog`, metavars | #31 checks `usage: todo `, `--db PATH`, `--due DATETIME`; #27 checks `required: COMMAND` |
| AR2-3 / SD01-13 default `now` host-dependent | #2 and #13 run in the fixed zone |
| SD01-12 §5.3's mechanism not held by M2 | §5.3 gives the fixture's code, teardown order included; the golden restates it for M1 and M2 |
| AR2-7 / SD01-14 exact files unread | §7.2 step 8 byte-compares `pyproject.toml` (any `version`) and `__init__.py` with §4.1 |
| AR2-7 strict `<`, `now` at an offset | #10 adds `now=base` (not listed) and a `now` at `+02:00` |
| observation: overdue tie order | #12 adds two tasks due at one instant, listed in id order |
| observation: #27 could write `todo.db` under a regression | #27 runs after `monkeypatch.chdir(tmp_path)` |
| W-1 §6 cited §2's module list by reference | §6 names the five modules |

Gate step 4 is tightened the same way, and adds the out-of-range id.

The 12 new or changed tests were prototyped against a scratch copy of the build with the three
behaviour changes made: all pass, and the build's own 40 tests still pass on that copy. One property
was corrected by the prototype: #33 first said standard error holds no `title`, but argparse's usage
line, `usage: todo add [-h] [--due DATETIME] title`, always does. It now says
`title must not be empty`.

### Declined

*   `__aenter__` closing its connection when the schema step fails (a kind-4 observation): the
    build does it and v0 did not, but no caller could be found that tells the difference.
*   Closing §2's list of test files: the build wrote no `conftest.py`.
*   Adding `pytest-asyncio` (M1's future-improvement line): the tests use `asyncio.run`.

## 2026-12-15 — Amendment while preparing todo-56-6: two golden lines `4141bab` missed

Reading todo-56-6's plan against the contract found that M2's carried text, copied verbatim from
the golden, contradicted §4.4 as amended at `4141bab` in two lines. `4141bab` rewrote `main`'s
printing and dropped its `OSError` arm in the contract and added the golden must-carry that says so,
but left two older golden lines standing:

*   "`main` catches only `CliError`, `sqlite3.Error` and `OSError`" (from `ca71577`), which also
    contradicted the new must-carry in the same bullet ("it does not catch `OSError`");
*   "a synchronous `main` … that runs `print(asyncio.run(run(args)))`", the shape before
    `4141bab`, in which `print` sat inside the database `try`.

The carried text governs a milestone's specification where they differ, so M2's coding agent could
have kept an `OSError` arm. No gate step tells the difference, and #30 still passes. The golden
now says `main` catches `CliError` and `sqlite3.Error` around `run`, `BrokenPipeError` around the
`print`, and nothing else, as §4.4 does, and that `main` runs `asyncio.run(run(args))`; the
printing is the next must-carry's. The contract is unchanged.

The Operator decided the amendment, and chose to carry it into todo-56-6's plan by a `plan:`
hand-edit commit in the build rather than a third plan: only M2's carried text changes, and
M2's synthesized specification already matched §4.4.

## 2026-12-15 — Amendment after the todo-56-6 pre-review

`AR_MODE1_PREREVIEW_todo-56-6.md` found 1 MED and 5 LOW, none blocking. Four were directive gaps
around this build's own behaviour changes; the other two were synthesis losses in the plan. The
Operator chose to amend before the build ran, and to carry the amendment into the plan by a `plan:`
hand-edit.

| finding | amendment |
|---|---|
| SD01-15 `main`'s "nothing else" has no test (MED) | #30 is parametrized over `KeyError`, `PermissionError` and `BrokenPipeError` raised by `TaskStore.list`, and adds an `ENOSPC` `OSError` raised by the `print`, errno asserted; §6 names the `print`'s half; the golden's must-carry quotes §6's scope ("a runtime error of §4.4's exit table") |
| SD01-16 A2's `OverflowError` path | #33 adds the aware `9999-12-31T23:30:00-01:00`, whose conversion raises `OverflowError`; argparse lets that through from a `type=` function |
| SD01-17 A1's lower bound | #32 adds `rm -9223372036854775809`, which argparse parses as a positional and SQLite cannot bind |
| SD01-19 no check reads the version; §4.1 showed `0.1.0` | gate step 8 compares `pyproject.toml` with its copy in the build's first commit, version included, and that copy with §4.1's block except its version line; §4.1's version line is `version = "…"`, which cannot be copied as a value and needs no bump; `hard-assets.toml` says to bump before `deltactl init` |
| SD01-18 §4.1's two fixed files reached M1 only as paraphrase | the golden carries `__init__.py`'s five lines, and says the build leaves `pyproject.toml` byte for byte; the plan's paraphrase is hand-edited |
| SD01-20 M2 misstated two premises of #22 | plan hand-edit only; no directive change |

Cases were added to existing tests rather than given new numbers, so §7.1 keeps 34 items and the
golden's ranges and §8 are unchanged.

The new cases were prototyped against a scratch copy of the promoted code with A1–A3 made exactly
as §4.4 states them, where all pass. Each fails on the drift it targets:
- `except (sqlite3.Error, OSError)` around `run` fails #30's `PermissionError` and
  `BrokenPipeError` cases;
- `except BrokenPipeError` around `run` fails its `BrokenPipeError` case;
- `except OSError` in place of `BrokenPipeError` around the `print` fails its `ENOSPC` case;
- a guard on the upper bound only fails #32's new case;
- `iso_datetime` catching only `ValueError` fails #33's new case.

The `ENOSPC` stream's `fileno()` returns a real file's descriptor, so the drifted `os.dup2` succeeds
and `main` returns `1` instead of raising; without it, `os.dup2` raises `UnsupportedOperation`, an
`OSError`, and only the errno assertion would tell the drift apart.

## 2026-12-16 — Amendment at the todo-56-6 close packet

`todo-56-6` reproduced the contract, and every amendment since todo-56-5 held on it. Its build
review (`AR_MODE2_BUILDREVIEW_todo-56-6.md`) found five LOW items. The Operator decided each.
The behaviour change reaches the code only through the next build.

### Behaviour decision

*   **A due time that cannot be shown is refused (§4.4, §6, §7.1 #26, #33; AR3-1).** A2 refused a
    due time `ensure_utc` cannot convert, but display converts again, to local time.
    `9999-12-31T23:00:00Z` was accepted, and every later `list` east of UTC ended in an
    `OverflowError` traceback, as in v0.1.0. `iso_datetime` now also refuses a UTC instant before
    `0001-01-02T00:00:00+00:00` or not before `9999-12-31T00:00:00+00:00`. Real offsets are
    under a day, so every accepted value displays in any zone. No add-time check can know the
    display zone, so a margin is the only refusal that holds.
    *   The alternative was a fallback `DUE` cell, which would also cover rows already stored.
        It was not chosen: it adds display behaviour to specify, for years 1 and 9999.
    *   Rows that v0.1.0 or v0.1.1 already stored are not migrated.

### Tests and gate tightened, with no change in behaviour

| finding | amendment |
|---|---|
| AR3-2 #22 bypassed `main` (M2 dropped §7.1's "each through `main([...])`" preamble) | #22 adds the two tasks and lists them through `main`; the golden's M2 bullet quotes the preamble and says #22 runs through `main` |
| AR3-3 three §4.2 properties guarded only by unrequired tests | #1 adds a `Task` constructed at `+02:00` holding UTC; #2 adds an explicit `now`, strict, at `+02:00` |
| AR3-4 `iso_datetime`'s return value unguarded (and M2's retrospective question) | §4.4 says the value is returned unconverted; #26 calls `iso_datetime` directly for an aware and a naive input; the golden carries it |
| AR3-5 gate step 8 compared text, so CRLF passed | step 8 says each comparison reads the files as bytes |
| observation: `todo --help` into a closed pipe exits `120` | §4.4's exit line scopes the quiet `1` to "while `main` prints" |

The new cases were prototyped against a scratch copy of the build with the widened refusal made.
All pass there, and each fails on the drift it targets:
- today's build fails #33's two new bounds;
- a refusal on one bound only fails the other bound;
- `list` sorted by title fails the new #22;
- returning the UTC value fails #26's direct call;
- `<=` in `is_overdue` fails #2's addition;
- the validator on `created_at` only fails #1's addition.

### Declined

*   The overdue tie in #12, which is equivalent on SQLite 3.54.1: the case is kept, because it
    guards the contract's order on any engine that scans differently.
*   Adopting the build's `test_package_layout`: gate step 7 holds the property, and the test as
    written would fail on any non-module file.
*   Re-applying v0.1.0's `test_table_example_utc` beside the promoted suite: `tests/` is
    build-owned, so a change after promotion is refused at release. The new #22 restores the
    guard in the next build, and gate step 3 holds it meanwhile.

## 2026-12-16 — Amendment after the todo-56-7 pre-review

The pre-review of `todo-56-7` (`AR_MODE1_PREREVIEW_todo-56-7.md`) found the plan faithful to
`7433311`, with two LOW guard gaps. The Operator had both amended before the build, and the plan
carries them by a `plan:` hand-edit. No behaviour changes.

| finding | amendment |
|---|---|
| SD01-21 B1's margin was tested only with aware values, so a build that compares a naive value as if it were UTC (the obvious repair of a `TypeError`) passed every test and gate step, and re-admitted AR3-1's traceback | #33 adds the naive `0001-01-02T01:00`, whose UTC instant in the fixed zone is `0001-01-01T23:00:00Z`; §4.4 and the golden say the instant is the one `ensure_utc` gives |
| SD01-22 M2's synthesizer dropped §4.4's example table, which #22 asserts "exactly", so a #22 built from a derived string would guard nothing after promotion | the golden's list-table must-carry quotes the three lines as one string, with the trailing newline |

The new case was prototyped in the fixed zone beside §4.4 as stated: §4.4 refuses it by the margin,
and the naive-as-UTC drift accepts it. On every value #26 and #33 already held, the two agree, so
only this case kills the drift. In the fixed zone the upper end has no naive value that reaches the
margin: a naive `9999-12-31` value fails conversion. One lower case kills the drift at both ends,
which it treats alike.

The table is quoted rather than prescribed by a planner rule, because carried text survives
synthesis verbatim. The quoted string was checked equal to §4.4's block.

### Declined

*   A west-zone case for the upper end: §5.3 allows another zone only where a test says so, and the
    lower case already kills the drift.
*   The upper bound to the microsecond (an observation): M2 carries the literal bound, and a build
    that derives it from `datetime.max` is unlikely. The build review reads the bound.
*   Rows stored by v0.1.0 or v0.1.1 inside the margin: not migrated, as decided at `7433311`.

## 2026-12-16 — Amendment at the todo-56-7 close packet

`todo-56-7` reproduced the contract, and every amendment since todo-56-6 held on it. Its build
review (`AR_MODE2_BUILDREVIEW_todo-56-7.md`) found two LOW items. The Operator decided each. No
behaviour changes. The tests and the gate step reach the code only through the next build.

| finding | amendment |
|---|---|
| AR4-1 §6 says the database error is one `todo: error:` line and cites #20, but #20 and gate step 4 pinned only its prefix. The oracle's suite held the line count, and the promotion of todo-56-7 drops it: a second line on standard error (a "hint") passed the build's suite and the gate | #20 and gate step 4 require one line ending in `\n`; the golden's error-line must-carry says the prefix is asserted on that one line. §6 no longer cites #33 for the one-line rule: #33's refusal is argparse's, two lines with `usage:` |
| O3 the upper bound held only to the second: a bound of `9999-12-30T23:59:59.999999` passed every test and the gate | #26 and the golden accept `9999-12-30T23:59:59.999999Z` |

Both were prototyped on a scratch copy of the build. The amended #20 passes on the build and
fails on the reviewer's second-line mutant (W-10). The new #26 value is accepted by the build and
refused by the microsecond-bound mutant (P2-01).

AR4-2, the README's closed-output line, is the README's, not the directive's: §4.4 already scopes
the quiet `1` to "while `main` prints". The README is narrowed at the promotion of todo-56-7.

### Declined

*   Re-applying the oracle's `test_unusable_database` beside the promoted suite, to keep AR4-1's
    guard in v0.1.2: `tests/` is build-owned, and release refuses a change after promotion. The
    property is unguarded from v0.1.2 until the next build; no known build breaks it.
*   Migrating, or showing, rows that v0.1.0 or v0.1.1 stored inside the margin (O2): as decided at
    `7433311`. A release note names the work-around.

## 2026-12-16 — Amendment after v0.1.2: due times before year 1000

A finding from outside the method: the Framework Architect ran v0.1.2's suite in a Linux container
(`python:3.12-slim`), and #26 failed with `ValueError: Invalid isoformat string:
'1-01-02T00:00:00.000000+00:00'`. The todo-56-6 pre-review had observed the `%Y` padding, and that
close packet declined it as out of scope for a host-direct project. `pyproject.toml` allows Python
`>=3.11` and the README names no platform, so the decline was wrong.

What was verified, in the local `python:3.11`, `3.12`, `3.13` and `3.15` images (no network) and on
the host:
- On Linux, Python 3.11 to 3.13 format a year below 1000 without padding (`1-01-02T…`), and
  `fromisoformat` cannot read it back. Python 3.15 pads on Linux and on macOS. 3.14 was not tested.
- With v0.1.2 on Linux 3.12, `add --due 0999-06-01T00:00:00Z` commits the row and then ends in that
  `ValueError`. Every later `list` fails until the task is removed. As text, such a year also
  orders after later years, so the overdue comparison would be wrong too.
- The host (macOS, 3.15) pads, so no build, gate or review here could see it.

### Behaviour decision (the Operator's)

*   **The lower bound moves to `1000-01-02T00:00:00+00:00` (§4.4, §6, §7.1 #26, #33).** Every
    accepted due time then has a four-digit year, in UTC and, with real offsets under a day, in any
    local zone. `%Y` formats it alike on every platform, and the text order stays the time order.
    #26 accepts `1000-01-02T00:00:00Z`; #33 refuses `1000-01-01T23:59:59Z` and the naive
    `1000-01-02T01:00` (SD01-21's case, moved). #33's `0001-01-01T00:30` stays, for the
    `ValueError` arm.
*   Prototyped on a scratch copy with the bound moved: 7 of 7 cases pass on the host and on Linux
    3.11 and 3.12. v0.1.2's code fails 3 of them on the host, so the guard needs no Linux run.

### Declined

*   Formatting the year padded whatever the platform (stored text by `isoformat`, the `DUE` cell's
    year padded by hand). It passed 53 of 53 on Linux 3.11, 3.12 and on the host, but on this host
    only a Linux run of the suite tells it from `strftime`, so its guard would need a container.
*   A gate step that runs the suite on Linux with Python 3.11 (Operator, "not now"): it needs Docker
    and network. Revisit if another platform gap appears.
*   Rows that v0.1.x stored on Linux with a year below 1000: not migrated, as at `7433311`. They
    break `list` until removed by id.
*   A Linux-only warning, "Event loop is closed", seen in the 3.11 and 3.12 runs: a warning, not a
    failure, and not examined.

## 2026-12-16 — Amendment after the todo-56-8 pre-review

The pre-review of `todo-56-8` (`AR_MODE1_PREREVIEW_todo-56-8.md`) found the plan faithful to
`a3572ae` and `225cb3e`, with one LOW guard gap and one observation. The Operator had both acted
on before the build. The plan carries them by a `plan:` hand-edit. No behaviour changes.

| item | amendment |
|---|---|
| SD01-23 the lower bound moved at `225cb3e` was pinned only to the second: #26 accepts `1000-01-02T00:00:00Z` and #33 refused `1000-01-01T23:59:59Z`, so any bound between them passed | #33 and the golden refuse `1000-01-01T23:59:59.999999Z`, as O3 did for the upper bound at `a3572ae` |
| observation: §6's "on any platform" is wider than any guard checks. On Windows, CPython's local-time conversion refuses times before 1970, so `list` over a year-1000 due time may fail there (inferred, not verified) | §6 says "on Linux and macOS" |

The new #33 value was prototyped on a scratch copy with the bound at `1000-01-02`: all cases pass.
With the bound half a second early, only the new value fails.

### Declined

*   A README line naming the supported platforms: the Operator kept the README as it is.
*   Verifying the Windows behaviour: no Windows host is at hand. §6 now claims only what the
    project's hosts and the Linux runs of `225cb3e` exercised.

## 2026-12-16 — Amendment at the todo-56-8 close packet

`todo-56-8` reproduced the contract, and every amendment since todo-56-7 held on it. Its build
review (`AR_MODE2_BUILDREVIEW_todo-56-8.md`) found one MED and one LOW item. The Operator decided
each. Both reach the code through the next build.

### Behaviour decision

*   **A failed open waits for aiosqlite's worker thread (§4.3, §7.1 #16; AR5-1).** On Linux,
    `todo --db nope/x.db list` sometimes printed, after its one `todo: error:` line, a thread
    traceback ending in `RuntimeError: Event loop is closed`: 17 of 200 runs in `python:3.12-slim`,
    0 of 200 on this host. Every release since v0.1.0 has it. aiosqlite 0.22.1's `_connect`, when
    `sqlite3.connect` fails, queues its stop item and re-raises without awaiting it. `asyncio.run`
    then closes the loop, and the worker, a non-daemon thread, posts its result to the closed loop.
    `__aenter__` now re-raises only after that thread has ended: 0 of 200 on Linux.
*   **Its guard runs on any host.** #16 slows the worker's queue so that the race always happens,
    and asserts that no thread but the main thread is alive once the open has raised. Prototyped as
    a storage test: the todo-56-8 build fails it on this host and on Linux 3.12; the fix passes
    both.
*   **The cost, accepted by the Operator:** the rule and its test name aiosqlite internals
    (`Connection._thread`, `aiosqlite.core._connection_worker_thread`, the queue's `get`), and
    `pyproject.toml` does not pin aiosqlite. A release of aiosqlite that renames them fails #16
    loudly, which is the point at which to revisit.
*   v0.1.3 (todo-56-8) is released with AR5-1 as a known issue, by the Operator's decision.

### Tests tightened, with no change in behaviour

| finding | amendment |
|---|---|
| AR5-2 §4.4 states `class CliError(Exception)` but no REQUIRED test held it; `CliError(BaseException)` passed the build's suite and the gate, and only the oracle's unrequired `test_helpers_direct` caught it | #18 adds "`CliError` is a subclass of `Exception`"; the golden carries it in M2 |

### Declined

*   Scoping AR5-1 by a Linux gate step: the forced test holds it on this host.
*   AR5-2's second half, an extra module in `src/todo/`: gate step 7 holds it, as §6 assigns.
*   O1, the id guard's order against the store's opening, for the third time: §4.4 says only that
    the store does not see the id. This build checks it after opening, unlike v0.1.2, so
    `todo done 99999999999999999999` in an empty directory now leaves a `todo.db`. Kind 3.

## 2026-12-16 — Amendment after the todo-56-9 pre-review

The plan review of `todo-56-9` (`AR_MODE1_PREREVIEW_todo-56-9.md`) found that `6d90912` left two
gaps, each confirmed on scratch copies of the promoted code, and one LOW. The Operator decided
each. `todo-56-9` is not built: the new pin changes `pyproject.toml`, which a build keeps from its
first commit. A new build, `todo-56-10`, is planned from this amendment and is still to be v0.1.4.

### Behaviour decisions

*   **A failed initialization closes, then waits (§4.3, #16, gate step 4; SD01-24).** The plan
    widened the join to a failure "opening the connection or initializing", and said nothing about
    closing first. Read literally, one handler that joins without closing passes every REQUIRED test
    and gate step. On a file that opens but is not a database, the worker never receives its stop
    item, the 5 s join times out, and the process never exits: `todo --db notes.txt list` was killed
    at 15 s, after its one error line. §4.3 now names all three failures, and closes before the
    join. `close()` returns at once when the open failed, so one handler serves both.
    *   #16's second clause runs unpatched on a file holding `not a database\n`. It kills the
        join-without-close form (thread alive after the 5 s join) and the no-close form (thread
        alive). It passes the fix and the promoted code, which closes; the promoted code passed it
        20 of 20 runs.
    *   #16's first clause still kills the promoted code.
    *   Gate step 4's new row runs the real command on such a file, within `10` s, so a hang shows
        in a real process.
*   **aiosqlite 0.22 or newer (§4.1, both `pyproject.toml` copies; SD01-25).** The wheels of
    0.19.0 and 0.21.0 have `class Connection(Thread)`, with no `_thread` and no
    `_connection_worker_thread`. Both appear in 0.22.0. On an older aiosqlite that `>=0.19` admits,
    the fix turns every unusable `--db` into a chained traceback, on every run and every host. That
    is worse than AR5-1, which occurred in 17 of 200 runs and only on Linux. 0.22 asks for Python 3.9
    or newer, inside `requires-python`. The accepted cost of naming internals was about a later
    release. This covers an earlier one.

### Gate and plan tightened, no change in behaviour

| finding | amendment |
|---|---|
| SD01-26 §4.5 says `__main__.py` "is exactly" its block; the todo-56-9 plan paraphrased it, and no step compared it | gate step 8 compares it with §4.5's block, without the list item's indent; the golden carries the five lines into M2 |

### Declined

*   A fallback for aiosqlite before 0.22 (`getattr(connection, "_thread", connection)`): it names
    more internals to cover versions the pin can exclude.
*   A hand edit of `todo-56-9`: it cannot take the pin, and a new plan carries all three without one.
*   The pre-review's O-1, a guard that the join runs off the loop: no outcome outside the process
    changes. The build review reads the handler.

## 2026-12-16 — Amendment after the todo-56-10 pre-review

The plan review of `todo-56-10` (`AR_MODE1_PREREVIEW_todo-56-10.md`) found one LOW, and the
Operator had it amended before the build. `pyproject.toml` does not change, so the plan takes it by
a `plan:` hand edit, with no new build.

### Behaviour decision

*   **The failure handler catches `BaseException` (§4.3, #16; SD01-27).** §4.3 said "fails" and
    named no class. A handler on `Exception` passed both clauses of #16 and every gate step. When
    the open is cancelled, the handler is skipped: by Ctrl-C while `todo` waits on a locked
    database, or by a task being cancelled. No close and no join run, the worker outlives the loop,
    and the "Event loop is closed" traceback comes back on that path. §4.3 now says any exception,
    `BaseException` included. #16's third clause slows the worker as in its first, and cancels a
    task opening a store after `0.05` s. Prototyped on scratch copies of todo-56-8, 5 runs each:
    the `except Exception` form fails it, as do the join-without-close and no-close forms. The fix
    and the promoted code pass it.

### Declined

*   The pre-review's O-2, a join on the init path that no outcome needs: §4.3 keeps one rule for
    all three failures, which is the simplest one to state and to test.
*   O-3, M2's fixture line that names only `Etc/GMT-2`: #22 fails visibly if a coder applies it
    there, so the narrowing cannot pass silently.
*   O-1 and O-4 (the blocking join, the queue wrapper): the build review reads them.

## 2026-12-17 — Amendment after the todo-56-10 build review

The build review of `todo-56-10` (`AR_MODE2_BUILDREVIEW_todo-56-10.md`) found one LOW, and the
Operator had it amended. The code does not change; the tests change at the next build.

### Test construction

| finding | amendment |
|---|---|
| AR6-1 #16's three clauses each asserted that no thread but the main thread is alive, so a worker one clause left behind failed the next: under "no join" the worker clause 1 leaves (still 0.3 s from its stop item) failed clause 2, which passes that mutant alone | each clause's thread check becomes "every thread then alive was already alive before that `asyncio.run` began", in §7.1 #16 and in the golden's must-carry |

Prototyped on a scratch copy of the build's tests, 3 runs each: with no join, only clause 1 fails;
with a join and no close, clauses 2 and 3 fail; the build's code passes all three. M1's
retrospective credited clause 2 with failing the no-join mutant; that was this leak.

### Declined

*   M1's declaration, the `is_alive()` check before the join: `Connection.__await__` starts the
    thread before `_connect` runs, so every failure the handler sees has a started thread, and the
    check only skips a join of a thread that has ended.
*   M1's future improvement, `pytest-asyncio` in place of the `sync` decorator: `pyproject.toml` is
    a fixed file, and the decorator runs every async test.
*   M2's future improvement, copying §7.1 into the milestone: M2's criteria carry #17 to #34,
    verbatim or restated without narrowing, and the build's tests cover each.
*   The review's O-2, a module logger bound in `storage.py` and never used: nothing observes it, and
    the coding persona's rule binds a logger only where a module logs.
*   O-1, the blocking join, stays declined as at `cbf4423`. O-3, O-5 and O-6 are records, not
    departures.
