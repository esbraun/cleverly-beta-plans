"""Fall-clause pass probability vs draw counts (bootstrap from ictm_poly.jsonl).  argv: mode"""
import json, sys, numpy as np
mode = sys.argv[1]
rows = [json.loads(l) for l in open("/tmp/claude-0/fix9-plan/ictm_poly.jsonl")]
rng = np.random.default_rng(2)
for L in "GTCS":
    g2 = np.array([r["gap"] for r in rows if r["law"] == L and r["n"] == 2000 and r["mode"] == mode])
    g20 = np.array([r["gap"] for r in rows if r["law"] == L and r["n"] == 20000 and r["mode"] == mode])
    out = {}
    for n2, n20 in ((40, 10), (40, 20), (40, 30), (80, 20), (80, 30)):
        ok = [np.median(rng.choice(g20, n20)) <= 0.5 * np.median(rng.choice(g2, n2)) for _ in range(20000)]
        out[f"{n2}/{n20}"] = round(float(np.mean(ok)), 3)
    print(json.dumps(dict(mode=mode, law=L, **out)))
