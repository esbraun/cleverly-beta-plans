"""argv: mode (pc|pu).  Bootstrap pass probability of the ic_gap clauses at the planned counts (40 at 2,000, 10 at 20,000)
from the oracle-hazard pilot draws in ictm_poly.jsonl (rev 2 design)."""
import json, numpy as np
rows = [json.loads(l) for l in open("/tmp/claude-0/fix9-plan/ictm_poly.jsonl")]
B = {"G": (0.10, 0.10), "T": (0.05, 0.03), "C": (0.10, 0.10), "S": (0.05, 0.05)}
MODE = __import__("sys").argv[1]
rng = np.random.default_rng(1)
for L, (b2k, b20k) in B.items():
    g2 = np.array([r["gap"] for r in rows if r["law"] == L and r["n"] == 2000 and r["mode"] == MODE])
    g20 = np.array([r["gap"] for r in rows if r["law"] == L and r["n"] == 20000 and r["mode"] == MODE])
    ok = np.zeros((4, 20000), bool)
    for t in range(20000):
        a = rng.choice(g2, 40); b = rng.choice(g20, 10)
        m2, m20 = np.median(a), np.median(b)
        ok[:, t] = [m20 <= 0.5 * m2, m2 <= b2k, b.max() <= b20k, False]
        ok[3, t] = ok[:3, t].all()
    print(json.dumps(dict(mode=MODE, law=L, n2k=g2.size, n20k=g20.size, med2k=round(float(np.median(g2)), 4), q90_2k=round(float(np.quantile(g2, .9)), 4),
                          max2k=round(float(g2.max()), 4), med20k=round(float(np.median(g20)), 4), max20k=round(float(g20.max()), 4),
                          fall=round(float(np.median(g20) / np.median(g2)), 3), bounds=[b2k, b20k],
                          p_fall=round(float(ok[0].mean()), 4), p_2k=round(float(ok[1].mean()), 4), p_20k=round(float(ok[2].mean()), 4), p_all=round(float(ok[3].mean()), 4))))
