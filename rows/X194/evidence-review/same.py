"""Digests of every estimate, SE, interval, band, label and curve on both trees; must agree."""
import json, os, subprocess, sys
BASE, NEW, PY = sys.argv[1:4]
S = [dict(n=800), dict(n=800, m=5, pairs=True), dict(n=800, clusters=4), dict(n=900, clusters=[[1,300],[60,10]]), dict(n=900, strata=3),
     dict(n=900, strata=3, clusters=3, scale="log_ratio"), dict(n=800, jk=20), dict(n=800, jk=20, opts=dict(repeats=2)), dict(n=800, weights=1),
     dict(n=800, opts=dict(repeats=2)), dict(n=800, levels=1), dict(n=800, scale="log_ratio"), dict(n=800, arms=3), dict(n=800, opts=dict(targeting_scheme="fold")),
     dict(n=800, opts=dict(n_bootstrap=8)), dict(n=800, clusters=[[20,20],[40,10]], opts=dict(n_bootstrap=8)), dict(n=800, opts=dict(multiplier_kind="normal")),
     dict(n=800, opts=dict(multiplier_kind="rademacher")), dict(n=800, opts=dict(simultaneous=False)), dict(n=800, opts=dict(cross_fit=False)), dict(n=800, clusters=8, opts=dict(cluster_variance="jackknife"))]
S = [c for c in S if len(sys.argv) < 5 or "n_bootstrap" in str(c)]
for c in S:
    r = []
    for t in (BASE, NEW):
        q = subprocess.run([PY, os.path.dirname(os.path.abspath(__file__)) + "/probe.py", json.dumps(c), "fit"], env=dict(os.environ, PYTHONPATH=t + "/src"), capture_output=True, text=True)
        r.append(tuple(json.loads(q.stdout.splitlines()[-1])[k] for k in ("digest", "rows")) if not q.returncode else q.stderr.strip().splitlines()[-1][:140])
    print("same" if r[0] == r[1] else "DIFFERENT", r[1], json.dumps(c), flush=True)
