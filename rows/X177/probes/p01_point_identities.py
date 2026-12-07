"""X177 probe 01: positivity report, truncation curve and covariate balance against the fit.

C2 exact identities on a weak-overlap binary point fit (L0 logistic learners):
  a. positivity_report reads the fit's own propensities and clip mask;
  b. truncation_curve: the fitted row reproduces the estimate, and each row equals a fresh
     fit at that g_bounds with the same folds and seed (retarget == refit for an L0 learner);
  c. covariate_balance's SMD by hand from the fit's clipped weights;
  d. no frame mutation, seed replay of the bands.
"""
from __future__ import annotations

import warnings

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression

from cleverly.estimators import TMLE
from cleverly.sensitivity import covariate_balance, positivity_report, truncation_curve

warnings.simplefilter("ignore")


def law(n: int = 3000, seed: int = 0) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    w1, w2, w3 = rng.normal(size=(3, n))
    g = 1 / (1 + np.exp(-(2.2 * w1 - 1.0 * w2)))  # weak overlap: many g < 0.01
    a = (rng.random(n) < g).astype(float)
    y = 1 + a + w1 + 0.5 * w2 + 0.3 * w3 + rng.normal(size=n)
    return pd.DataFrame({"W1": w1, "W2": w2, "W3": w3, "A": a, "Y": y})


def est(g_bounds="auto", **kw):
    return TMLE(
        outcome_learner=LinearRegression(),
        treatment_learner=LogisticRegression(max_iter=1000),
        n_folds=3,
        g_bounds=g_bounds,
        q_bounds=(-30.0, 30.0),
        estimands=("ate", "ey", "att"),
        random_state=0,
        **kw,
    )


frame = law()
before = frame.copy(deep=True)
res = est().fit(frame, outcome="Y", treatment="A").single()
assert frame.equals(before), "frame mutated"
print("fitted g_bounds", res.config.g_bounds, "estimates\n", res.estimates[["estimand", "estimate"]] if hasattr(res.estimates, "columns") else res.estimates)

# a. positivity report
rep = positivity_report(res)
facade = res.diagnostics.support()
g1 = res.nuisance.propensity.arm(1.0)
lo, hi = res.config.g_bounds
clip_units = int(((g1 < lo) | (g1 > hi)).sum())
print("a. truncated count", rep.truncated["count"], "by hand", clip_units)
qs = {q: float(np.quantile(g1, q)) for q in rep.propensity_quantiles["overall"]}
print("a. quantiles agree", all(np.isclose(qs[q], rep.propensity_quantiles["overall"][q], rtol=0, atol=1e-15) for q in qs))
gc = np.clip(g1, lo, hi)
w_t = 1 / gc[frame.A == 1]
kish = w_t.sum() ** 2 / (w_t ** 2).sum()
print("a. treated Kish", rep.effective_sample_size["treated"]["effective"], "by hand", kish)
print("a. facade type", type(facade).__name__)

# b. truncation curve
curve = res.diagnostics.truncation_curve()
frame_c = curve.to_frame()
print(frame_c.head(4).to_string())
fitted = frame_c[frame_c["is_fitted_bound"]] if "is_fitted_bound" in frame_c else None
print("b. fitted-row max |delta|", None if fitted is None else float(fitted["delta_from_fitted"].abs().max()))
mod = truncation_curve(res)
print("b. module type", type(mod).__name__, "facade type", type(curve).__name__, "frames equal", mod.equals(frame_c))
worst = 0.0
for (bl, bu), block in frame_c.groupby(["bound", "upper_bound"]):
    bl, bu = float(bl), float(bu)
    r2 = est(g_bounds=(bl, bu)).fit(frame, outcome="Y", treatment="A").single()
    e2 = {k: v.psi for k, v in r2.estimates.items()}
    for _, row in block.iterrows():
        d = abs(row["psi"] - e2[row["estimand"]]) if "psi" in row else float("nan")
        worst = max(worst, d)
        tf = float(((r2.nuisance.propensity.arm(1.0) < bl) | (r2.nuisance.propensity.arm(1.0) > bu)).mean())
        if "truncated_fraction" in row and abs(row["truncated_fraction"] - tf) > 1e-12 and row["estimand"].startswith("ate"):
            print("   truncated_fraction mismatch", bl, bu, row["truncated_fraction"], tf)
print("b. max |curve - refit at pair|", worst)

# c. covariate balance by hand
bal = covariate_balance(res, random_state=1)
bf = bal.to_frame()
print(bf.to_string())
w = np.where(frame.A == 1, 1 / gc, 1 / (1 - gc))
for col in ["W1", "W2", "W3"]:
    x = frame[col].to_numpy()
    t, c = frame.A.to_numpy() == 1, frame.A.to_numpy() == 0
    m1 = np.average(x[t], weights=w[t]); m0 = np.average(x[c], weights=w[c])
    v1 = np.var(x[t]); v0 = np.var(x[c])
    smd = (m1 - m0) / np.sqrt((v1 + v0) / 2)
    raw = (x[t].mean() - x[c].mean()) / np.sqrt((v1 + v0) / 2)
    print(f"c. {col} hand weighted {smd:.6f} raw {raw:.6f}")
bal2 = covariate_balance(res, random_state=1)
print("d. seed replay identical", bal2.to_frame().equals(bf))
print(bal.summary())
