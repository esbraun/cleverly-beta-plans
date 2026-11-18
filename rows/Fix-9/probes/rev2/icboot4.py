"""Fall-clause pass probability for thresholds 0.5 and 0.6 and draw counts (bootstrap from
ictm_poly.jsonl, shipped design 'pc'); and the probability that the pre-fix control passes."""
import json, numpy as np
rows = [json.loads(l) for l in open("/tmp/claude-0/fix9-plan/ictm_poly.jsonl")]
sh = [json.loads(l) for l in open("/tmp/claude-0/fix9-plan/ictm.jsonl")]
rng = np.random.default_rng(3)
for L in "GTC":
    g2 = np.array([r["gap"] for r in rows if r["law"] == L and r["n"] == 2000 and r["mode"] == "pc"])
    g20 = np.array([r["gap"] for r in rows if r["law"] == L and r["n"] == 20000 and r["mode"] == "pc"])
    s2 = np.array([r["gap"] for r in sh if r["law"] == L and r["n"] == 2000 and r["mode"] == "shipped"])
    s20 = np.array([r["gap"] for r in sh if r["law"] == L and r["n"] == 20000 and r["mode"] == "shipped"])
    out = {}
    for thr in (0.5, 0.6):
        for n2, n20 in ((40, 20), (80, 30)):
            ok = [np.median(rng.choice(g20, n20)) <= thr * np.median(rng.choice(g2, n2)) for _ in range(20000)]
            out[f"{thr}@{n2}/{n20}"] = round(float(np.mean(ok)), 3)
        okc = [np.median(rng.choice(s20, 30)) <= thr * np.median(rng.choice(s2, 80)) for _ in range(20000)]
        out[f"control_pass@{thr}"] = round(float(np.mean(okc)), 3)
    print(json.dumps(dict(law=L, **out)))
