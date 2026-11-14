"""Rev 3 ic_gap pass probabilities from the rev 3 oracle gaps (grids4 + rread, nearest-secant end bins).  Fall clause and the
2,000-median clause by bootstrap at 80 and 30 draws; the 20,000 'each gap' clause by a lognormal
fitted to the 20,000 gaps (a bootstrap cannot exceed the sample maximum).  Controls: the
probability that each control passes the clause it must fail."""
import json, numpy as np
from scipy.stats import norm
A = [json.loads(l) for l in open("/tmp/claude-0/fix9-plan/ictm_r3n.jsonl")]
Bs = [json.loads(l) for l in open("/tmp/claude-0/fix9-plan/ictmb_n.jsonl")] + [r for r in map(json.loads, open("/tmp/claude-0/fix9-plan/ictmb.jsonl")) if r["mode"] in ("shipped", "r2")]
SH = [json.loads(l) for l in open("/tmp/claude-0/fix9-plan/ictm.jsonl")]
rng = np.random.default_rng(3)
BOUNDS = {"G": (0.10, 0.10), "T": (0.05, 0.04), "C": (0.10, 0.10), "S": (0.05, 0.05), "B": (0.04, 0.03), "U": (0.04, 0.03)}


def gaps(rows, law, n, mode):
    return np.array([r["gap"] for r in rows if r["law"] == law and r["n"] == n and r["mode"] == mode])


def clauses(g2, g20, b2, b20, fall=0.6, R=20000):
    m2 = np.array([np.median(rng.choice(g2, 80)) for _ in range(R)])
    m20 = np.array([np.median(rng.choice(g20, 30)) for _ in range(R)])
    lg = np.log(g20); p1 = norm.cdf((np.log(b20) - lg.mean()) / lg.std(ddof=1))
    return dict(fall=round(float(np.mean(m20 <= fall * m2)), 4), b2000=round(float(np.mean(m2 <= b2)), 4),
                each20k=round(float(p1 ** 30), 4), fall05=round(float(np.mean(m20 <= 0.5 * m2)), 4))


for L in "GTCS":
    out = clauses(gaps(A, L, 2000, "r3"), gaps(A, L, 20000, "r3"), *BOUNDS[L])
    if L != "S":
        out["control_shipped"] = clauses(gaps(SH, L, 2000, "shipped"), gaps(SH, L, 20000, "shipped"), *BOUNDS[L])
    print(json.dumps(dict(law=L, **out)))
for L in "UB":
    out = clauses(gaps(Bs, L, 2000, "r3s"), gaps(Bs, L, 20000, "r3s"), *BOUNDS[L])
    out["control_support_ignored"] = clauses(gaps(Bs, L, 2000, "r3"), gaps(Bs, L, 20000, "r3"), *BOUNDS[L])
    out["control_shipped"] = clauses(gaps(Bs, L, 2000, "shipped"), gaps(Bs, L, 20000, "shipped"), *BOUNDS[L])
    r2 = gaps(Bs, L, 2000, "r2"); out["control_rev2_median2000"] = round(float(np.median(r2)), 3)
    print(json.dumps(dict(law=L, **out)))
