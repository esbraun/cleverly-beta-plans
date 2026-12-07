"""X137 before/after harness cells in alternation.  usage: drive.py LANE_NAME BUDGET_GB CELL..."""
import json, os, subprocess, sys
PY = "/home/user/cleverly-tmle/.venv/bin/python"
ROOT = "/home/user/cleverly-beta-plans/external-review/library-audit-2026-12-06"
SRC = {"before": None, "after": "/tmp/x137/wt3/src"}
BASE = json.load(open("/tmp/x137/before/modeliteratedmean/build-R0/spec.json"))
CELLS = {}
for m, tag in (("iterated_mean", "im"), ("hazard", "hz")):
    for n in (10_000, 30_000, 300_000):
        CELLS[f"{tag}-n{n//1000}k"] = dict(n=n, p=100, opts={"model": m}, **({"repeats": 1} if n == 300_000 and m == "hazard" else {}))
    for p in (20, 300):
        CELLS[f"{tag}-p{p}"] = dict(n=100_000, p=p, opts={"model": m}, **({"repeats": 1} if p == 300 else {}))
    for n in (10_000, 30_000):
        CELLS[f"{tag}-pooled-n{n//1000}k"] = dict(n=n, p=100, opts={"model": m, "pooled": True})
    for n in (10_000, 30_000, 100_000):
        CELLS[f"{tag}-pooled-cf0-n{n//1000}k"] = dict(n=n, p=100, opts={"model": m, "pooled": True, "cross_fit": False})
for m, tag in (("iterated_mean", "im"), ("hazard", "hz")):
    CELLS[f"{tag}-R0"] = dict(n=100_000, p=100, opts={"model": m})
    CELLS[f"{tag}-pooled-R0"] = dict(n=100_000, p=100, opts={"model": m, "pooled": True})
CELLS["im-pooled-jobs4"] = dict(n=100_000, p=100, opts={"model": "iterated_mean", "pooled": True}, n_jobs=4)
CELLS["hz-pooled-int8"] = dict(n=100_000, p=100, opts={"model": "hazard", "pooled": True}, intervals=8)

lane, budget = sys.argv[1], float(sys.argv[2])
for i, name in enumerate(sys.argv[3:]):
    c = CELLS[name]
    for side in (("before", "after") if i % 2 == 0 else ("after", "before")):
        out = f"/tmp/x137/ladder/{side}/{name}"
        if os.path.exists(f"{out}/record.json"):
            continue
        os.makedirs(out, exist_ok=True)
        spec = dict(BASE, cell_id=name, group="x137", route_options=c["opts"],
                    data=dict(BASE["data"], n=c["n"], p=c["p"], **({"intervals": c["intervals"]} if "intervals" in c else {})),
                    n_jobs=c.get("n_jobs", 1), repeats=c.get("repeats", BASE["repeats"]), memory_budget_bytes=int(budget * 2**30))
        json.dump(spec, open(f"{out}/spec.json", "w"), indent=1)
        env = dict(os.environ)
        env.pop("PYTHONPATH", None)
        if SRC[side]:
            env["PYTHONPATH"] = SRC[side]
        with open(f"/tmp/x137/ladder/{lane}.log", "a") as log:
            log.write(f"start {side} {name}\n"); log.flush()
            subprocess.run([PY, "-m", "harness", "cell", f"{out}/spec.json", "--out", out], cwd=ROOT, env=env, stdout=log, stderr=subprocess.STDOUT)
with open(f"/tmp/x137/ladder/{lane}.log", "a") as log:
    log.write("LANEDONE\n")
