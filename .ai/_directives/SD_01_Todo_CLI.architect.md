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
    text in SQL. `isoformat()` drops the fraction when it is zero, so `…:00+00:00` would sort after
    `…:00.500000+00:00`. The one-shot code fixed this with an explicit format; the test of a due
    time with and without milliseconds holds it.
*   **Validation before SQL (§4.3, §6).** The one-shot code built a throwaway `Task` before the
    insert so that an empty title never reaches the database.
*   **`main` does not catch `SystemExit` (§4.4, §6).** Exit `2` belongs to argparse; catching it
    would turn usage errors into status `1` or a second message.
*   **The gate replays the README (§7.2 step 3).** A README claim the code contradicts blocks a
    release, so the gate checks the published walkthrough literally.
