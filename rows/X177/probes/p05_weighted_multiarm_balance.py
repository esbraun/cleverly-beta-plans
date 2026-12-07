"""X177 probe 05: covariate_balance by hand on a weighted fit and on a three-arm fit (exact).

Weighted: omega_i = w_i / clip(g(A_i)); spread from base-weighted (reliability) variances.
Three arms: each arm vs the rest, Hajek means with each row's own-arm weight; the spread is
the root mean of the arms' variances (docs: 'the spread arms').
Also positivity_report's ESS on the weighted fit and its multi-arm truncation count.
"""
from __future__ import annotations

import warnings

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression

from cleverly.estimators import TMLE
from cleverly.sensitivity import covariate_balance, positivity_report

warnings.simplefilter("ignore")
rng = np.random.default_rng(7)
n = 2000
w1, w2 = rng.normal(size=(2, n))


def wvar(x, w):
    t = w.sum(); m = (w * x).sum() / t
    return (w * (x - m) ** 2).sum() / (t - (w ** 2).sum() / t)


def est(**kw):
    return TMLE(outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(max_iter=3000),
                n_folds=3, random_state=0, q_bounds=(-30.0, 30.0), **kw)


# weighted binary
g = 1 / (1 + np.exp(-(1.5 * w1)))
a = (rng.random(n) < g).astype(float)
f = pd.DataFrame({"W1": w1, "W2": w2, "A": a, "Y": a + w1 + rng.normal(size=n), "wt": rng.exponential(size=n) + 0.1})
res = est(g_bounds=(0.05, 0.95)).fit(f, outcome="Y", treatment="A", weights="wt").single()
gh = res.nuisance.propensity.arm(1.0)
gc = np.clip(gh, 0.05, 0.95)
om = f.wt.to_numpy() * np.where(a == 1, 1 / gc, 1 / (1 - gc))
bt = covariate_balance(res, draws=0).to_frame().set_index("covariate")
t, c = a == 1, a == 0
for col in ("W1", "W2"):
    x = f[col].to_numpy()
    sp = np.sqrt((wvar(x[t], f.wt.to_numpy()[t]) + wvar(x[c], f.wt.to_numpy()[c])) / 2)
    smd = (np.average(x[t], weights=om[t]) - np.average(x[c], weights=om[c])) / sp
    raw = (np.average(x[t], weights=f.wt[t]) - np.average(x[c], weights=f.wt[c])) / sp
    print(f"weighted {col}: lib w={bt.loc[col,'smd_weighted']:.10f} hand={smd:.10f} | lib raw={bt.loc[col,'smd_unweighted']:.10f} hand={raw:.10f} | spread lib={bt.loc[col,'spread']:.10f} hand={sp:.10f}")
rep = positivity_report(res)
wt_t = (f.wt.to_numpy() / gc)[t]
print("weighted ESS treated lib", rep.effective_sample_size["treated"]["effective"], "hand", wt_t.sum() ** 2 / (wt_t ** 2).sum())
print("weighted truncated count lib", rep.truncated["count"], "hand", int(((gh < 0.05) | (gh > 0.95)).sum()))

# three arms
eta = np.column_stack([np.zeros(n), 1.2 * w1, -1.0 * w1 + 0.8 * w2])
p = np.exp(eta) / np.exp(eta).sum(1, keepdims=True)
a3 = np.array([rng.choice(3, p=pi) for pi in p]).astype(float)
f3 = pd.DataFrame({"W1": w1, "W2": w2, "A": a3, "Y": a3 + w1 + rng.normal(size=n)})
r3 = est(g_bounds=(0.03, 0.97)).fit(f3, outcome="Y", treatment="A").single()
P = np.column_stack([r3.nuisance.propensity.arm(float(k)) for k in range(3)])
lo, hi = r3.config.g_bounds
own = P[np.arange(n), a3.astype(int)]
omega = 1 / np.clip(own, lo, hi)
b3 = covariate_balance(r3, draws=0).to_frame()
print(b3[["contrast", "covariate", "smd_weighted", "spread"]].to_string())
for k in range(3):
    gk, rk = a3 == k, a3 != k
    for col in ("W1", "W2"):
        x = f3[col].to_numpy()
        sp_all = np.sqrt(np.mean([np.var(x[a3 == j], ddof=1) for j in range(3)]))
        sp_pair = np.sqrt((np.var(x[gk], ddof=1) + np.var(x[rk], ddof=1)) / 2)
        smd = (np.average(x[gk], weights=omega[gk]) - np.average(x[rk], weights=omega[rk]))
        print(f"arm {k} {col}: hand diff/sp_all={smd/sp_all:.10f} diff/sp_pair={smd/sp_pair:.10f}")
r3p = positivity_report(r3)
print("3-arm truncated count lib", r3p.truncated["count"], "hand (any arm cell outside)", int(((P < lo) | (P > hi)).any(1).sum()))
print(r3p.summary())
