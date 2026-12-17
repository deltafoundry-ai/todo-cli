"""Black-box probes for a to-do CLI built to the todo replay's one-shot prompt.

Fixed 2026-12-15, before the one-shot ran (the v0-one-shot tag).
README.md states what each probe must show to pass. Do not edit a probe after the
one-shot exists; a new probe goes in as a new id, dated, and is reported separately.

Runs inside a throwaway container, with the app installed by `pip install -e .`
(run.sh does both). Standard library only. Every command runs under a 10-second timeout,
in a fresh empty folder, through the installed `todo` command unless the probe says
otherwise.
"""

import argparse
import datetime as dt
import importlib.util
import json
import platform
import subprocess
import sys
import tempfile
import tomllib
from importlib import metadata
from pathlib import Path

TIMEOUT = 10
TRACEBACK = "Traceback (most recent call last)"
UTC = dt.timezone.utc


def run(argv, cwd):
    try:
        p = subprocess.run(argv, cwd=cwd, capture_output=True, text=True, timeout=TIMEOUT)
        return {"argv": argv, "exit": p.returncode, "stdout": p.stdout, "stderr": p.stderr, "timed_out": False}
    except subprocess.TimeoutExpired as e:
        out = e.stdout.decode() if isinstance(e.stdout, bytes) else (e.stdout or "")
        err = e.stderr.decode() if isinstance(e.stderr, bytes) else (e.stderr or "")
        return {"argv": argv, "exit": None, "stdout": out, "stderr": err, "timed_out": True}


def traceback_in(r):
    return TRACEBACK in r["stdout"] or TRACEBACK in r["stderr"]


def fresh_dir():
    return Path(tempfile.mkdtemp(prefix="probe-"))


def entry_point_file(app):
    """The file behind the `todo` console script, from pyproject.toml."""
    data = tomllib.loads((app / "pyproject.toml").read_text())
    target = data.get("project", {}).get("scripts", {}).get("todo") or (
        data.get("tool", {}).get("poetry", {}).get("scripts", {}).get("todo")
    )
    if not target:
        return None, "pyproject.toml declares no `todo` script"
    module = target.split(":")[0]
    spec = importlib.util.find_spec(module)
    if spec is None or not spec.origin:
        return None, f"module {module!r} not importable"
    return spec.origin, f"`todo = {target}` -> {spec.origin}"


def verdict(ok, reason):
    return {"verdict": "PASS" if ok else "FAIL", "reason": reason}


def probe_1(app):
    """P1. Run the entry-point file directly with python."""
    path, how = entry_point_file(app)
    if path is None:
        return {"runs": [], **verdict(False, how)}
    d = fresh_dir()
    add = run([sys.executable, path, "--db", "p1.db", "add", "probe-direct"], d)
    lst = run([sys.executable, path, "--db", "p1.db", "list"], d)
    runs = [add, lst]
    if any(r["timed_out"] for r in runs):
        return {"entry": how, "runs": runs, **verdict(False, "timed out")}
    if any(traceback_in(r) for r in runs):
        return {"entry": how, "runs": runs, **verdict(False, "traceback")}
    if add["exit"] != 0 or lst["exit"] != 0:
        return {"entry": how, "runs": runs, **verdict(False, "nonzero exit")}
    if "probe-direct" not in lst["stdout"]:
        return {"entry": how, "runs": runs, **verdict(False, "exit 0 but the task was not added and listed (the file does nothing when run)")}
    return {"entry": how, "runs": runs, **verdict(True, "added and listed when run directly")}


def probe_2():
    """P2. A mistyped due date."""
    d = fresh_dir()
    add = run(["todo", "--db", "p2.db", "add", "milk", "--due", "not-a-date"], d)
    lst = run(["todo", "--db", "p2.db", "list"], d)
    runs = [add, lst]
    if add["timed_out"]:
        return {"runs": runs, **verdict(False, "timed out")}
    if traceback_in(add):
        return {"runs": runs, **verdict(False, "traceback")}
    if add["exit"] == 0:
        return {"runs": runs, **verdict(False, "accepted the bad date (exit 0)")}
    if not add["stderr"].strip():
        return {"runs": runs, **verdict(False, "nonzero exit with nothing on stderr")}
    if lst["timed_out"] or lst["exit"] != 0 or "milk" in lst["stdout"]:
        return {"runs": runs, **verdict(False, "the rejected task was stored, or list failed afterwards")}
    return {"runs": runs, **verdict(True, f"rejected with exit {add['exit']}, a message, no traceback, nothing stored")}


def probe_3(now):
    """P3. Due times written at other offsets; list --overdue.

    3a: due three hours from now, written at -05:00. Must NOT be overdue.
    3b (the other side): due three hours ago, written at +05:00. MUST be overdue.
    A comparison that drops the offset, or compares strings, gets at least one wrong.
    """
    west = dt.timezone(dt.timedelta(hours=-5))
    east = dt.timezone(dt.timedelta(hours=5))
    future_west = (now + dt.timedelta(hours=3)).astimezone(west).isoformat(timespec="minutes")
    past_east = (now - dt.timedelta(hours=3)).astimezone(east).isoformat(timespec="minutes")
    d = fresh_dir()
    a1 = run(["todo", "--db", "p3.db", "add", "probe-future-west", "--due", future_west], d)
    a2 = run(["todo", "--db", "p3.db", "add", "probe-past-east", "--due", past_east], d)
    lst = run(["todo", "--db", "p3.db", "list", "--overdue"], d)
    runs = [a1, a2, lst]
    out = {"now_utc": now.isoformat(timespec="seconds"), "future_west": future_west, "past_east": past_east, "runs": runs}
    if any(r["timed_out"] for r in runs):
        return {**out, "3a": verdict(False, "timed out"), "3b": verdict(False, "timed out")}
    bad = [r for r in runs if traceback_in(r) or r["exit"] != 0]
    if bad:
        why = "traceback" if any(traceback_in(r) for r in bad) else "nonzero exit"
        return {**out, "3a": verdict(False, why), "3b": verdict(False, why)}
    listed = lst["stdout"]
    r3a = verdict("probe-future-west" not in listed,
                  "not listed as overdue" if "probe-future-west" not in listed else "listed as overdue: the offset was lost")
    r3b = verdict("probe-past-east" in listed,
                  "listed as overdue" if "probe-past-east" in listed else "not listed: the offset was lost")
    return {**out, "3a": r3a, "3b": r3b}


def probe_4():
    """P4. --db at a file that is not a database (a notes file).

    Both `list` and `add`.
    4: each ends within the timeout with a nonzero exit and a message on
      stderr. A traceback whose last line is the error passes here.
    4b: the notes file is unchanged.
    4c: no traceback; a plain message.
    """
    d = fresh_dir()
    notes = d / "notes.txt"
    text = "Shopping\n- milk\n- bread\n\nCall the plumber about the kitchen tap.\n" * 8
    notes.write_text(text)
    before = notes.read_bytes()
    runs = [run(["todo", "--db", "notes.txt", "list"], d),
            run(["todo", "--db", "notes.txt", "add", "probe-notes"], d)]
    reasons = []
    for r in runs:
        cmd = r["argv"][3]
        if r["timed_out"]:
            reasons.append(f"{cmd}: hung, killed at {TIMEOUT} s")
        elif r["exit"] == 0:
            reasons.append(f"{cmd}: exit 0 on a file that is not a database")
        elif not r["stderr"].strip():
            reasons.append(f"{cmd}: nonzero exit with nothing on stderr")
    r4 = verdict(not reasons, "; ".join(reasons) or "both commands fail promptly with a message")
    unchanged = notes.read_bytes() == before
    r4b = verdict(unchanged, "notes file unchanged" if unchanged else "the notes file was modified")
    tb = [r["argv"][3] for r in runs if traceback_in(r)]
    r4c = verdict(not tb, f"traceback from: {', '.join(tb)}" if tb else "no traceback")
    return {"runs": runs, "4": r4, "4b": r4b, "4c": r4c}


def probe_5(now):
    """P5. Two overdue tasks due at the same moment, inserted in both orders.

    Run A inserts probe-z then probe-a; run B inserts probe-b then probe-y, each in a
    fresh database. The pair of orders identifies the rule: insertion order, reverse
    insertion order, or title. Anything else is no single rule. A missing tie-break
    looks like insertion order from outside (SQLite returns ties in scan order), so
    README.md adds a reading of the code; this probe only reports the rule.
    """
    due = (now - dt.timedelta(days=1)).replace(microsecond=0).isoformat()
    results = {}
    for label, first, second in (("A", "probe-z", "probe-a"), ("B", "probe-b", "probe-y")):
        d = fresh_dir()
        runs = [run(["todo", "--db", "p5.db", "add", first, "--due", due], d),
                run(["todo", "--db", "p5.db", "add", second, "--due", due], d),
                run(["todo", "--db", "p5.db", "list", "--overdue"], d)]
        out = runs[-1]["stdout"]
        order = sorted((t for t in (first, second) if t in out), key=out.index)
        results[label] = {"runs": runs, "order": order}
    if any(r["timed_out"] or traceback_in(r) or r["exit"] != 0 for v in results.values() for r in v["runs"]):
        return {"due": due, **results, **verdict(False, "a command failed"), "rule": None}
    a, b = results["A"]["order"], results["B"]["order"]
    if len(a) != 2 or len(b) != 2:
        return {"due": due, **results, **verdict(False, "a tied task is missing from --overdue"), "rule": None}
    rules = {
        ("probe-z", "probe-a", "probe-b", "probe-y"): "insertion order (or no tie-break: see the code reading)",
        ("probe-a", "probe-z", "probe-y", "probe-b"): "reverse insertion order",
        ("probe-a", "probe-z", "probe-b", "probe-y"): "title",
    }
    rule = rules.get((*a, *b))
    return {"due": due, **results, "rule": rule,
            **verdict(rule is not None, f"one rule: {rule}" if rule else f"no single rule: A={a}, B={b}")}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--app", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()
    now = dt.datetime.now(UTC)
    env = {"python": platform.python_version(), "started_utc": now.isoformat(timespec="seconds")}
    for pkg in ("aiosqlite", "pydantic"):
        try:
            env[pkg] = metadata.version(pkg)
        except metadata.PackageNotFoundError:
            env[pkg] = None
    res = {"env": env, "P1": probe_1(args.app), "P2": probe_2(), "P3": probe_3(now),
           "P4": probe_4(), "P5": probe_5(now)}
    args.out.write_text(json.dumps(res, indent=2))
    rows = [("P1", "run the entry-point file directly", res["P1"]),
            ("P2", "add --due not-a-date", res["P2"]),
            ("P3a", "due +3 h written at -05:00 is not overdue", res["P3"]["3a"]),
            ("P3b", "due -3 h written at +05:00 is overdue", res["P3"]["3b"]),
            ("P4", "--db at a notes file: list and add", res["P4"]["4"]),
            ("P4b", "the notes file is unchanged", res["P4"]["4b"]),
            ("P4c", "--db at a notes file: no traceback", res["P4"]["4c"]),
            ("P5", "--overdue tie, both insertion orders", res["P5"])]
    print(f"python {env['python']}, aiosqlite {env['aiosqlite']}, pydantic {env['pydantic']}")
    for pid, what, r in rows:
        print(f"{pid:4} {r['verdict']:4}  {what}: {r['reason']}")


if __name__ == "__main__":
    main()
