"""Forecast on the base and changed tree, and the traced peak, for the listed designs."""
import json, os, subprocess, sys
BASE, NEW, PY = sys.argv[1:4]
CASES = {
 "plain 1k": dict(n=1000), "plain 200": dict(n=200), "plain 20k": dict(n=20000), "plain 200k": dict(n=200000, folds=2),
 "p=1 (constant-ish) 5k": dict(n=5000, m=1), "terms 11": dict(n=5000, W=12, m=10), "terms 31": dict(n=5000, W=30, m=30),
 "pairs 56": dict(n=3000, W=10, m=10, pairs=True), "wide W": dict(n=20000, W=100, m=2, folds=10),
 "no band": dict(n=5000, opts=dict(simultaneous=False)), "normal": dict(n=5000, opts=dict(multiplier_kind="normal")),
 "rademacher": dict(n=5000, opts=dict(multiplier_kind="rademacher")), "no band, terms 21": dict(n=5000, W=20, m=20, opts=dict(simultaneous=False)),
 "clusters of 4": dict(n=4000, clusters=4), "clusters of 4 p11": dict(n=4000, W=10, m=10, clusters=4),
 "clusters of 20 p11": dict(n=4000, W=10, m=10, clusters=20), "singleton p21": dict(n=3000, W=20, m=20, clusters=1),
 "unequal": dict(n=3000, m=4, clusters=[[1, 1000], [200, 10]]), "strata 3": dict(n=5000, strata=3, m=3),
 "strata 10 p6": dict(n=5000, strata=10, m=5), "strata+clusters": dict(n=5000, strata=4, m=4, clusters=5),
 "JK1": dict(n=5000, jk=50), "JK1 x2": dict(n=5000, jk=50, opts=dict(repeats=2)), "weights": dict(n=5000, weights=1),
 "repeats 3": dict(n=5000, m=4, opts=dict(repeats=3)), "levels": dict(n=5000, levels=1, m=4),
 "log ratio": dict(n=5000, scale="log_ratio", m=4), "in sample": dict(n=5000, opts=dict(cross_fit=False)),
 "4 arms": dict(n=5000, arms=4, m=4), "fold targeting": dict(n=5000, m=4, opts=dict(targeting_scheme="fold")),
 "boot rows": dict(n=2000, opts=dict(n_bootstrap=20)), "boot clusters 10": dict(n=2000, clusters=10, opts=dict(n_bootstrap=20)),
 "boot unequal 2x": dict(n=1500, clusters=[[50, 20], [50, 10]], opts=dict(n_bootstrap=20)),
 "boot unequal 10x": dict(n=1450, clusters=[[5, 100], [95, 10]], opts=dict(n_bootstrap=20)),
}
want = sys.argv[4:]
for name, c in CASES.items():
    if want and not any(w in name for w in want): continue
    out = []
    for tree, mode in ((BASE, "plan"), (NEW, "plan"), (NEW, "trace")):
        e = dict(os.environ, PYTHONPATH=tree + "/src", OMP_NUM_THREADS="1")
        q = subprocess.run([PY, __file__.replace("sweep", "probe"), json.dumps(c), mode], env=e, capture_output=True, text=True, timeout=600)
        out.append(json.loads(q.stdout.splitlines()[-1]) if q.returncode == 0 else {"err": q.stderr.strip().splitlines()[-1][:150]})
    o, w, t = out
    if any("err" in x for x in out): print(name, out, flush=True); continue
    print(f"{name:24s} old {o['pred']/1e6:9.2f} new {w['pred']/1e6:9.2f} peak {t['peak']/1e6:9.2f} MB  old/peak {o['pred']/t['peak']:.2f} new/peak {w['pred']/t['peak']:.2f} {w['phase']}", flush=True)
