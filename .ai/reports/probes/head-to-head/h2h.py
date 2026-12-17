import json, os, shutil, subprocess, sys, time
muts = json.load(open("/w/mutants.json"))
out = {"versions": {}, "mutants": []}
def pytest(v, label):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTHONPYCACHEPREFIX=f"/tmp/pyc/{v}-{label}-{time.time_ns()}")
    t = time.time()
    try:
        r = subprocess.run([f"/tmp/venv-{v}/bin/python", "-m", "pytest", "-x", "-q", "-p", "no:cacheprovider"],
                           cwd=f"/tmp/{v}", env=env, capture_output=True, text=True, timeout=180, stdin=subprocess.DEVNULL)
        rc, tail = r.returncode, (r.stdout.strip().splitlines() or [""])[-1]
    except subprocess.TimeoutExpired:
        rc, tail = "timeout", ""
    return rc, tail, round(time.time() - t, 1)
for v in ("v0", "v014"):
    rc, tail, s = pytest(v, "baseline")
    out["versions"][v] = {"baseline_rc": rc, "baseline": tail}
    if rc != 0:
        print("BASELINE FAILED", v, tail); sys.exit(1)
for m in muts:
    row = {"id": m["id"], "what": m["what"]}
    for v in ("v0", "v014"):
        f, old, new = m[v]
        path = f"/tmp/{v}/src/todo/{f}"
        src = open(path).read()
        n = src.count(old)
        if n != 1:
            row[v] = {"verdict": f"SITE COUNT {n}"}; continue
        open(path, "w").write(src.replace(old, new))
        rc, tail, s = pytest(v, m["id"])
        open(path, "w").write(src)
        verdict = "survived" if rc == 0 else ("caught" if rc in (1, "timeout") else f"error rc={rc}")
        row[v] = {"verdict": verdict, "rc": rc, "tail": tail, "s": s}
    out["mutants"].append(row)
    print(m["id"], row["v0"]["verdict"], "|", row["v014"]["verdict"], "|", m["what"], flush=True)
for v in ("v0", "v014"):
    rc, tail, s = pytest(v, "after")
    out["versions"][v]["after_rc"] = rc; out["versions"][v]["after"] = tail
    print("after", v, rc, tail)
json.dump(out, open("/out/results.json", "w"), indent=1)
