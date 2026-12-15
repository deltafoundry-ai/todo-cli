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
