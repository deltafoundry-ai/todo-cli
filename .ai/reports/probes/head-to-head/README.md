# Head-to-head: the one-shot's tests against v0.1.4's, on the same planted bugs

Run 2026-12-17.

- `mutants.json`: 31 small deliberate bugs (mutants). Each is written once for `v0-one-shot`'s code
  and once for v0.1.4's, so that both break the same behaviour. Each targets something both
  versions get right and the README describes.
- `h2h.py`, `run.sh`: the harness. Each version is installed in its own virtual environment in a
  throwaway `python:3.12-slim` container, with `TZ=America/Chicago`. For each mutant, the harness
  checks that the replaced text occurs exactly once, applies it, and runs that version's own test
  suite (`pytest -x`, with a fresh bytecode cache per run). It then restores the file. Both
  versions' suites are run unmutated before and after, and pass both times. Exit 0 counts as
  survived and exit 1 as caught.
- `results.json`, `versions.txt`: the results and the package versions.

To rerun, from a checkout of this repository:

```sh
H=/tmp/todo-h2h; mkdir -p $H/out
cp .ai/reports/probes/head-to-head/{h2h.py,mutants.json,run.sh} $H/
git archive v0-one-shot | (mkdir $H/v0 && tar -x -C $H/v0)
git archive v0.1.4 | (mkdir $H/v014 && tar -x -C $H/v014)
docker run --rm -v $H:/w:ro -v $H/out:/out python:3.12-slim bash /w/run.sh
```

**Result:** v0-one-shot's 22 tests caught 28 of 31; v0.1.4's 55 caught 31 of 31. The three that
v0-one-shot's suite missed:
- M01: `--overdue` includes a task due exactly now;
- M04: tied overdue tasks are listed newest first;
- M21: the list shows due times in UTC instead of local time.

**Caveat:** the bugs were chosen by hand, by someone who knew the project's contract. They are a
fair sample of what the README describes, not a random one.
