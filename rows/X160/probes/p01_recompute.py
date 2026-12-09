"""R1-R5, R8, R16, R20: recompute max-T and BH from the entries; labels, sorting, records."""

import numpy as np
import pandas as pd
from scipy import stats

from _common import exposures_frame, tmle
from cleverly import rank_exposures

frame = exposures_frame(n=900, m=3, seed=7, effects=[0.25, 0.0, 0.1])
rng = np.random.default_rng(1)
frame["L3"] = rng.integers(0, 3, len(frame))  # 3-level candidate
frame["Y"] = frame["Y"] + 0.2 * (frame["L3"] == 2)
cands = ("X0", "X1", "X2", "L3")
res = rank_exposures(frame, outcome="Y", candidates=cands, covariates=("W1", "W2"),
                     estimator=tmle(cross_fit=False))
df = res.to_frame()
print(df.to_string())
entries = list(res)
adj = np.array([e.adjusted_pvalue for e in entries])
print("R2 sorted by adjusted p:", bool(np.all(np.diff(adj) >= 0)))
print("R1 parameters:", [e.parameter for e in entries])
print("R3 adjustment sets:", {e.candidate + ":" + e.parameter: e.adjustment_set for e in entries})
p = np.array([e.estimate.pvalue for e in entries])
t_lib = stats.norm.isf(p / 2)
wald = np.array([abs(e.estimate.psi) / np.sqrt(e.estimate.variance) for e in entries])
print("R4 isf(p/2) vs Wald |psi|/se max diff:", float(np.max(np.abs(t_lib - wald))))
# independent covariance from influence curves
ic = np.column_stack([e.estimate.influence_curve for e in entries])
cov = np.cov(ic, rowvar=False)
corr = cov / np.sqrt(np.outer(np.diag(cov), np.diag(cov)))
print("R16 correlation recorded vs np.corrcoef(IC) max diff:",
      float(np.max(np.abs(np.asarray(res.correlation) - corr))))
try:
    res.correlation[0, 1] = 0.0
    print("R16 correlation writable: FAIL")
except ValueError:
    print("R16 correlation read-only: pass")
# independent step-down, same seed and draws, entry order
B = res.multiplier_draws
z = np.abs(np.random.default_rng(res.multiplier_seed).standard_normal((B, len(entries)))
           @ np.linalg.cholesky(np.asarray(res.correlation)).T)
order = np.argsort(-t_lib, kind="stable")
mine = np.empty(len(entries))
running = 0.0
for k, i in enumerate(order):
    rest = order[k:]
    running = max(running, np.mean(z[:, rest].max(axis=1) >= t_lib[i]))
    mine[i] = min(1.0, max(running, p[i]))
print("R5 step-down recompute max diff:", float(np.max(np.abs(mine - adj))))
# single-step (no step-down) bound: adjusted <= single-step
print("R5 adjusted >= raw p:", bool(np.all(adj >= p)))
print("R16 records:", res.method, res.error_rate, res.multiplier_draws, res.multiplier_seed)
# BH
bh = rank_exposures(frame, outcome="Y", candidates=cands, covariates=("W1", "W2"),
                    estimator=tmle(cross_fit=False), adjustment="bh")
pb = np.array([e.estimate.pvalue for e in bh])
m = len(pb)
o = np.argsort(pb)
r = np.minimum.accumulate((pb[o] * m / np.arange(1, m + 1))[::-1])[::-1]
ref = np.empty(m); ref[o] = np.minimum(r, 1)
print("R8 BH recompute max diff:", float(np.max(np.abs(ref - np.array([e.adjusted_pvalue for e in bh])))))
print("R8 BH method/error_rate/support:", bh.method, bh.error_rate, bh.adjustment_support)
print("R9 max-T adjustment_support at n=900:", res.adjustment_support)
print("R20 support column present:", "support" in df.columns,
      "; entry supports:", sorted({str(e.estimate.support.status if hasattr(e.estimate.support,'status') else e.estimate.support) for e in entries}))

# Diagnose: recompute step-down with draws in the candidate (fit) order
fit_order = []
for c in cands:
    fit_order += sorted((i for i, e in enumerate(entries) if e.candidate == c),
                        key=lambda i: entries[i].parameter)
R = np.asarray(res.correlation)[np.ix_(fit_order, fit_order)]
zf = np.abs(np.random.default_rng(0).standard_normal((B, len(entries))) @ np.linalg.cholesky(R).T)
z2 = np.empty_like(zf); z2[:, fit_order] = zf
mine2 = np.empty(len(entries)); running = 0.0
for k, i in enumerate(order):
    running = max(running, np.mean(z2[:, order[k:]].max(axis=1) >= t_lib[i]))
    mine2[i] = min(1.0, max(running, p[i]))
print("R5 step-down recompute with draws in fit order, max diff:", float(np.max(np.abs(mine2 - adj))))
for e in entries:
    tw = abs(e.estimate.psi) / np.sqrt(e.estimate.variance)
    print(e.candidate, e.parameter, "isf(p/2)=", stats.norm.isf(e.estimate.pvalue / 2), "wald=", tw,
          "inference=", getattr(e.estimate, "inference", None), "widened=", getattr(e.estimate, "rule_widened", None))
single = np.array([np.mean(z2.max(axis=1) >= ti) for ti in t_lib])
print("R5 adjusted <= single-step max-T (same draws):", bool(np.all(adj <= np.maximum(single, p) + 1e-12)))
