"""X149 probe 12: clusters counted by positive weight mass; the replicate centring warning.

Run from the cleverly-tmle clone.
"""

from __future__ import annotations

import warnings

import numpy as np
import pandas as pd
from scipy.linalg import hadamard
from scipy.special import expit
from sklearn.linear_model import LinearRegression, LogisticRegression

from cleverly import CausalStudy, CounterfactualMean, PointTreatment, ReplicateDesign
from cleverly.estimators import TMLE

results = []
rng = np.random.default_rng(2)
n, J = 1500, 30
cl = np.repeat(np.arange(J), n // J)
w = rng.normal(size=n)
a = rng.binomial(1, expit(0.3 * w))
y = rng.binomial(1, expit(-0.2 + 0.5 * a + 0.4 * w)).astype(float)
wt = np.ones(n)
wt[cl < 5] = 0.0  # five clusters carry no weight
f = pd.DataFrame({"Y": y, "A": a, "W": w, "cl": cl, "wt": wt})
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    r = TMLE(outcome_learner=LogisticRegression(), treatment_learner=LogisticRegression(), cross_fit=False, random_state=0).fit(
        f, outcome="Y", treatment="A", covariates=["W"], id="cl", weights="wt"
    ).single()
e = r.estimates["ate"]
results.append(("zero-weight clusters not counted: reference_df = 25 - 2", e.reference_df == 23, f"df={e.reference_df}, n_clusters={e.n_clusters}"))
ic = np.asarray(e.influence_curve)
S_pos = np.array([ic[cl == c].sum() for c in range(5, J)])
S_all = np.array([ic[cl == c].sum() for c in range(J)])
var_pos = len(S_pos) / n**2 * np.var(S_pos, ddof=1)
var_all = len(S_all) / n**2 * np.var(S_all, ddof=1)
# The df counts positive-mass clusters (25); the variance sums over all 30, the zero-mass ones
# entering as zero totals (the survey domain convention). Documented for the df, not for the
# variance: X149-F4.
print(f"variance: reported {e.std_error**2:.6g}, all clusters {var_all:.6g}, positive-mass only {var_pos:.6g}")
results.append(("variance over every cluster, zero-mass ones as zero totals", np.isclose(e.std_error**2, var_all, rtol=1e-8), f"{e.std_error**2} vs {var_all}"))

# replicate centring: a converged fit stays silent; a fit stopped early (max_iter=1, loose) is not checked
fr = pd.DataFrame({"Y": rng.normal(size=1600) + a.repeat(2)[:1600], "A": a.repeat(2)[:1600], "W": w.repeat(2)[:1600]})
fr["sw"] = 1.0
psu = np.arange(1600) % 32
fr["stratum"], fr["psu"] = psu // 2, psu
half = hadamard(32)[:, 1:17][:, psu // 2].T > 0
cols = []
for k in range(32):
    keep = (psu % 2 == 0) == half[:, k]
    fr[f"b{k}"] = np.where(keep, 2.0, 0.0)
    cols.append(f"b{k}")
study = CausalStudy(fr, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W",), weights="sw", cluster="psu",
                                               replicates=ReplicateDesign(columns=tuple(cols), type="BRR", strata="stratum", degf=16)))
with warnings.catch_warnings(record=True) as caught:
    warnings.simplefilter("always")
    rr = study.estimate(CounterfactualMean(), method="tmle", cross_fit=False, outcome_by_arm=True, random_state=0,
                        outcome_learner=LinearRegression(), treatment_learner=LogisticRegression())
centring = [str(x.message) for x in caught if "centr" in str(x.message).lower() or "unsolved" in str(x.message).lower()]
results.append(("converged replicate fit raises no centring warning", not centring, "; ".join(centring)[:200]))

for nm, good, detail in results:
    print(("PASS " if good else "FAIL ") + nm + ("" if good else "  " + detail))
print(f"{sum(g for _, g, _ in results)}/{len(results)} pass")
