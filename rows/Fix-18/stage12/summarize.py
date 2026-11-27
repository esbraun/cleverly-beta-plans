import json, sys, numpy as np
from pathlib import Path
d = Path(__file__).parent
for arm in ("stage1b", "stage2", "stage3"):
    rows = [json.loads(l) for l in open(d / f"{arm}.jsonl")]
    rows.sort(key=lambda r: r["replicate"])
    est = np.array([r["estimate"] for r in rows]); se = np.array([r["se"] for r in rows])
    truth = rows[0]["truth"]; pn = np.array([r["pn_d0"] for r in rows])
    cv = np.array([r["curve_var"] for r in rows]); v0 = np.array([r["var_d0"] for r in rows])
    V = est.var(ddof=1); R = est - truth - pn
    cov = np.mean(np.abs(est - truth) <= 1.959964 * se)
    print(arm, "n_rep", len(rows), "reps", rows[0]["replicate"], rows[-1]["replicate"])
    print(f"  V={V:.6g}  Var(R)/V={R.var(ddof=1)/V:.4f}  2Cov(pn_d0,R)/V={2*np.cov(pn,R,ddof=1)[0,1]/V:.4f}  mean(R)/sqrt(V)={R.mean()/np.sqrt(V):.4f}")
    print(f"  SE ratio mean(se)/sqrt(V)={se.mean()/np.sqrt(V):.4f}  median(curve_var/var_d0)={np.median(cv/v0):.4f}  coverage={cov:.4f}")
