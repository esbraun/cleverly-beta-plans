"""Pass probabilities of the gated clauses at the rev 4 R, by resampling the committed probe rows."""

import numpy as np
import pandas as pd
from scipy.stats import beta

rng = np.random.default_rng(20261113)
d = pd.read_csv("probe5_rows.csv.gz")
d["err"] = d.psi - d.truth
d["se_opt"] = np.where(np.isfinite(d.se_pw), np.maximum(d.se_ic, d.se_pw), d.se_ic)

SIMS, BOOT = 600, 250


def cp_lower(k, n, a=0.01):
    return beta.ppf(a / 2, k, n - k + 1) if k > 0 else 0.0


def cp_upper(k, n, a=0.01):
    return beta.ppf(1 - a / 2, k + 1, n - k) if k < n else 1.0


def reading(err, se, R):
    out = {"red_narrow": 0, "red_wide": 0, "conservative": 0, "calibrated": 0,
           "floor": 0, "bias": 0, "all": 0}
    n0 = len(err)
    margin = 0.25 - 2.576 / np.sqrt(R)
    for _ in range(SIMS):
        idx = rng.integers(0, n0, R)
        e, s = err[idx], se[idx]
        ratio = s.mean() / e.std(ddof=1)
        b = rng.integers(0, R, (BOOT, R))
        rb = s[b].mean(1) / e[b].std(1, ddof=1)
        lo, hi = np.quantile(rb, [0.005, 0.995])
        k = int((np.abs(e) <= 1.959964 * s).sum())
        floor = cp_lower(k, R) >= 0.90
        bias = abs(e.mean()) / e.std(ddof=1) <= margin
        if lo < 0.93:
            key = "red_narrow"
        elif lo > 1.25:
            key = "red_wide"
        elif hi > 1.07:
            key = "conservative"
        else:
            key = "calibrated"
        out[key] += 1
        out["floor"] += floor
        out["bias"] += bias
        out["all"] += floor and bias and key in ("conservative", "calibrated")
    return {k: v / SIMS for k, v in out.items()} | {"ratio_pt": se.mean() / err.std(ddof=1)}


CELLS = [
    ("pricing_exact_d5", 1_800),
    ("lawb_correct_d3", 2_800),
    ("lawb_primary_d3", 1_000),
]
rows = []
for config, R in CELLS:
    for (est, name), g in d[d.config == config].groupby(["est", "estimand"]):
        r = reading(g.err.to_numpy(), g.se_opt.to_numpy(), R)
        rows.append({"config": config, "est": est, "estimand": name[:14], "R": R, **r})
        print(rows[-1], flush=True)

# Wald control on the 1,000 committed tau5 draws: upper bound below 0.95 at R = 1,800.
for (est, name), g in d[d.config == "pricing_exact_d3"].groupby(["est", "estimand"]):
    p = float((np.abs(g.err) <= 1.959964 * g.se_ic).mean())
    hits = 0
    for _ in range(4000):
        k = rng.binomial(1800, rng.beta(0.5 + p * 1000, 0.5 + (1 - p) * 1000))
        hits += cp_upper(k, 1800) < 0.95
    print({"wald_control": est, "estimand": name[:14], "cov": p, "pass": hits / 4000}, flush=True)

pd.DataFrame(rows).to_csv("passprob.csv", index=False)
