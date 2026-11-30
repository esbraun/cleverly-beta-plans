"""The adaptive pilot readings, as the design test would pin them (mean SE over SD, bias in SDs,
coverage on the reported range-logit interval; controls on the symmetric Wald interval)."""
import json, glob, sys
import numpy as np
from scipy.stats import norm
S = sys.argv[1]
rows = [json.loads(l) for f in sorted(glob.glob(S + "/*.jsonl")) for l in open(f)] if not S.endswith(".jsonl") else [json.loads(l) for l in open(S)]
z = norm.ppf(0.975)
e = np.array([r["psi"] - r["truth"] for r in rows]); se = np.array([r["se"] for r in rows])
n = len(e); sd = e.std(ddof=1)
cov = float(np.mean([r["lower"] <= r["truth"] <= r["upper"] for r in rows]))
out = {"draws": n, "ratio": se.mean() / sd, "bias": e.mean() / sd, "coverage": cov,
       "wald": float(np.mean(np.abs(e) <= z * se)),
       "below": float(np.mean([r["upper"] < r["truth"] for r in rows])),
       "above": float(np.mean([r["lower"] > r["truth"] for r in rows])),
       "oracle_ratio": np.mean([r["oracle_se"] for r in rows]) / sd,
       "shrunken": float(np.mean(np.abs(e) <= z * 0.8 * se)), "shrunken_ratio": 0.8 * se.mean() / sd,
       "seconds": float(np.mean([r["seconds"] for r in rows])),
       "warnings": int(sum(r["warnings"] for r in rows))}
noise = np.random.default_rng(20271997).standard_normal(n) * 1.015554 / np.sqrt(3200)
out["noise_ratio"] = se.mean() / (e + noise).std(ddof=1); out["noise"] = float(np.mean(np.abs(e + noise) <= z * se))
for k in (1, 2, 3):
    w = np.array([r[f"weight_log_rmse_{k}"] for r in rows]); out[f"weight_log_rmse_{k}"] = [float(np.median(w)), *map(float, np.percentile(w, [10, 90]))]
for label in sorted({r["label"] for r in rows}):
    sub = [r for r in rows if r["label"] == label]; ee = np.array([r["psi"] - r["truth"] for r in sub]); ss = np.array([r["se"] for r in sub])
    out[f"ratio_{label}"] = (len(sub), ss.mean() / ee.std(ddof=1))
rng = np.random.default_rng(1)
b = [se[i].mean() / e[i].std(ddof=1) for i in (rng.integers(0, n, n) for _ in range(4000))]
out["ratio_99"] = list(map(float, np.percentile(b, [0.5, 99.5])))
print(json.dumps({k: (round(v, 6) if isinstance(v, float) else v) for k, v in out.items()}, indent=1))
