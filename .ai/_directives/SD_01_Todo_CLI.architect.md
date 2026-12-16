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
