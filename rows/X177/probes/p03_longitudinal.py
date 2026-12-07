"""X177 probe 03: node weights, balance over time and the longitudinal truncation curve.

  a. node_weights: used == 1/cumulative on followers (static plan, unit weights);
     cumulative == clip(cumulative_unbounded, bounds); cumulative_unbounded is the product of
     the fit's own node probabilities (re-fitted by hand, in-sample logistic, n_folds=1);
     share_beyond_bounds by hand.
  b. truncation_curve(bounds=[...]): the fitted pair reproduces the estimate; a row equals a
     fresh fit at that g_bounds (n_folds=1, deterministic learners).
  c. covariate_balance -> BalanceOverTime; node-1 weighted SMD of W1 across A1 by hand.
"""
from __future__ import annotations

import warnings

import numpy as np
from sklearn.linear_model import LinearRegression, LogisticRegression

from cleverly.datasets import make_longitudinal
from cleverly.longitudinal import LTMLE, node_weights
from cleverly.sensitivity import covariate_balance

warnings.simplefilter("ignore")
frame, truth = make_longitudinal(n=2000, seed=1)
before = frame.copy(deep=True)
SPEC = dict(outcome="Y", treatment=["A1", "A2"], baseline=["W1", "W2"], time_varying=[[], ["L2"]], censoring=["C1", "C2"])


def fit(g_bounds=None):
    kw = {} if g_bounds is None else {"g_bounds": g_bounds}
    return LTMLE(
        {"always": 1, "never": 0},
        n_folds=1,
        outcome_learner=LinearRegression(),
        treatment_learner=LogisticRegression(C=1e6, max_iter=2000),
        censoring_learner=LogisticRegression(C=1e6, max_iter=2000),
        **kw,
    ).fit(frame, **SPEC)


res = fit()
print("frame unchanged", frame.equals(before))
print({k: round(v.psi, 5) for k, v in res.estimates.items()})
nw = node_weights(res, regimen="always")
print("a. bounds", nw.bounds, "times", nw.times, "kinds", nw.node_kinds, "unit_weights", nw.unit_weights)
f = nw.followed
print("a. used == 1/cumulative on followers:", np.allclose(nw.used[f], (1 / nw.cumulative)[f], rtol=1e-12, atol=0))
lo, hi = nw.bounds
print("a. cumulative == clip(unbounded):", np.array_equal(nw.cumulative, np.clip(nw.cumulative_unbounded, lo, hi)))
# by hand: in-sample logistic of A1 on W1,W2; C1 on W1,W2,A1 among ...; product
X1 = frame[["W1", "W2"]].to_numpy()
g1 = LogisticRegression(C=1e6, max_iter=2000).fit(X1, frame.A1).predict_proba(X1)[:, 1]
c1m = LogisticRegression(C=1e6, max_iter=2000)
# which rows train C1? try all rows with A1 observed
c1 = c1m.fit(np.column_stack([X1, frame.A1]), frame.C1).predict_proba(np.column_stack([X1, np.ones(len(frame))]))[:, 1]
hand1 = g1 * c1
d1 = np.abs(hand1 - nw.cumulative_unbounded[:, 0])
print("a. node-1 cumulative_unbounded vs hand g1*c1: max abs diff", float(d1.max()), "(hand g1 only:", float(np.abs(g1 - nw.cumulative_unbounded[:, 0]).max()), ")")
print("a. share_beyond_bounds", nw.share_beyond_bounds, "effective_n", nw.effective_n)
tf = nw.to_frame()
print("a. to_frame rows", len(tf), "== n*T", len(frame) * len(nw.times))

# b. truncation curve
curve = res.diagnostics.truncation_curve(bounds=[0.01, 0.05, (0.1, 0.9)])
cf = curve.to_frame()
print(cf[["lower_bound", "upper_bound", "estimand", "psi", "is_fitted_bound", "delta_from_fitted", "evaluated_score_cells", "truncated_score_cells"]].to_string())
worst = 0.0
for (bl, bu), block in cf.groupby(["lower_bound", "upper_bound"]):
    r2 = fit(g_bounds=(float(bl), float(bu)))
    for _, row in block.iterrows():
        worst = max(worst, abs(row["psi"] - r2.estimates[row["estimand"]].psi))
print("b. max |curve - fresh fit at pair|", worst)

# c. balance over time
bal = covariate_balance(res, random_state=0)
print(type(bal).__name__)
bf = bal.to_frame()
print(bf.columns.tolist())
print(bf.head(12).to_string())
# node 1, W1 across A1, among uncensored? weights 1/g(A1)
a1 = frame.A1.to_numpy(); w1 = frame.W1.to_numpy()
gb = np.clip(g1, lo, hi)
w = np.where(a1 == 1, 1 / gb, 1 / (1 - gb))
m1 = np.average(w1[a1 == 1], weights=w[a1 == 1]); m0 = np.average(w1[a1 == 0], weights=w[a1 == 0])
s = np.sqrt((np.var(w1[a1 == 1], ddof=1) + np.var(w1[a1 == 0], ddof=1)) / 2)
print(f"c. hand node-1 W1 SMD weighted {(m1 - m0) / s:.6f} unweighted {(w1[a1==1].mean() - w1[a1==0].mean()) / s:.6f}")
print(bal.summary())
