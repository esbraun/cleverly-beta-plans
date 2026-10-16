"""X43 family-P sizing from the pilot summary (summarize_p.py output).

1. The primary rung: the smallest n with |standardized bias| <= 0.25 on every contrast,
   in sample and cross-fitted.
2. The calibration R by the arm-pooled predictive rule over the four point cells at a
   calibration size (one arm: family P; one law, so k_a = 1 for the shared-mean term).
Usage: PYTHONPATH=src:. python size_p.py summary.csv
"""
import math, sys
import numpy as np, pandas as pd
from scipy.stats import chi2, norm
from tests.studies.canonical_full_refit_bootstrap import calibration_pass_probability

t = pd.read_csv(sys.argv[1])
contrasts = t[t.estimand.str.startswith("ate_ipsi") & ~t.estimand.str.contains(r"\[V=")]
prim = contrasts[contrasts.config.isin(["in_sample", "crossfit"])]
worst = prim.groupby("n").standardized_bias.apply(lambda s: s.abs().max())
print("worst |std bias| per rung (in_sample, crossfit contrasts):"); print(worst.round(4).to_string())
ok = [n for n, v in worst.items() if v <= 0.25]
print("primary rung:", min(ok) if ok else None)

def _pass(R, ratio, noise, bias=0.0):
    z = float(norm.ppf(0.975))
    cov = float(norm.cdf(z * ratio - bias) - norm.cdf(-z * ratio - bias))
    return calibration_pass_probability(R, true_se_ratio=ratio, coverage=cov, se_noise=noise)

GATED = "ate_ipsi[T_a vs natural course]"
CELLS = {"point_contrast_t_a": ("crossfit", GATED),
         "point_contrast_t_b": ("crossfit", "ate_ipsi[T_b vs natural course]"),
         "point_known_t_a": ("known", GATED),
         "point_stratified_t_a_v1": ("stratified", GATED + "[V=1.0]")}

def family(R, cells):
    ratios = np.array([c[1] for c in cells.values()])
    m = ratios.mean(); dof = len(ratios) - 1
    pooled = float(((ratios - m) ** 2).sum() / dof)
    noise_var = [r**2 * (1 / (2 * (k - 1)) + s**2 / k) for k, r, s, b in cells.values()]
    upper = dof * pooled / float(chi2.ppf(0.20, dof))
    tau = math.sqrt(max(0.0, upper - float(np.mean(noise_var))))
    shared = math.sqrt(pooled / 1)
    x, w = np.polynomial.hermite_e.hermegauss(41); w = w / w.sum()
    total = 0.0
    for node, weight in zip(x, w):
        mean = m + shared * node
        joint = 1.0
        for k, r, s, b in cells.values():
            joint *= (sum(wi * _pass(R, mean + tau * xi, s, b) for xi, wi in zip(x, w))
                      if tau > 0 else _pass(R, mean, s, b))
        total += weight * joint
    return total, m, pooled, tau

for n in sorted(t.n.unique()):
    cells = {}
    for label, (config, name) in CELLS.items():
        row = t[(t.config == config) & (t.n == n) & (t.estimand == name)]
        if row.empty: break
        r = row.iloc[0]
        cells[label] = (int(r.replicates), float(r.se_ratio), float(r.se_noise), float(r.standardized_bias))
    if len(cells) < 4: continue
    print(f"\nn={n}: cells (k, ratio, noise, bias):")
    for label, c in cells.items(): print("  ", label, tuple(round(v, 4) for v in c), "cov", round(float(t[(t.n==n)&(t.config==CELLS[label][0])&(t.estimand==CELLS[label][1])].coverage.iloc[0]),4))
    for R in range(400, 4401, 400):
        p, m, pooled, tau = family(R, cells)
        print(f"   R={R}: family pass {p:.4f} (mean ratio {m:.4f}, pooled var {pooled:.2e}, tau {tau:.4f})")
