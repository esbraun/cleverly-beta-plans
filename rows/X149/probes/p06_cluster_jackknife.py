"""X149 probe 06: the delete-one-cluster jackknife of an in-sample LTMLE fit, by hand refits.

Run from the cleverly-tmle clone.
"""

from __future__ import annotations

import warnings

import numpy as np
from scipy import stats
from sklearn.linear_model import LinearRegression, LogisticRegression

from cleverly.datasets import make_longitudinal
from cleverly.longitudinal import LTMLE

warnings.simplefilter("ignore")
results = []

frame, _ = make_longitudinal(n=600, seed=3)
J = 12
frame["cl"] = np.random.default_rng(0).integers(0, J, size=len(frame))
spec = dict(
    outcome="Y",
    treatment=["A1", "A2"],
    baseline=["W1", "W2"],
    time_varying=[[], ["L2"]],
    censoring=["C1", "C2"],
)


def est(**kw):
    return LTMLE(
        {"always": 1, "never": 0},
        outcome_learner=LinearRegression(),
        treatment_learner=LogisticRegression(max_iter=1000),
        censoring_learner=LogisticRegression(max_iter=1000),
        n_folds=1,
        random_state=0,
        **kw,
    )


res = est(cluster_variance="jackknife").fit(frame, id="cl", **spec)
names = list(res.estimates)
print("estimates:", names)
loo = {name: [] for name in names}
for g in range(J):
    sub = frame[frame["cl"] != g].reset_index(drop=True)
    r = est().fit(sub, id="cl", **spec)
    for name in names:
        e = r.estimates[name]
        loo[name].append(e.log_psi if e.scale == "ratio" and e.log_psi is not None else e.psi)
for name in names:
    e = res.estimates[name]
    th = np.array(loo[name])
    var = (J - 1) / J * np.sum((th - th.mean()) ** 2)
    ok = np.isclose(e.std_error**2, var, rtol=1e-6)
    results.append((f"{name} jackknife variance by hand", ok, f"{e.std_error**2:.6g} vs {var:.6g}"))
    df_ok = e.reference_df == J - 2
    results.append((f"{name} reference_df = J-2", df_ok, str(e.reference_df)))
    if e.interval_scale == "identity" and e.scale != "ratio":
        tq = stats.t.ppf(0.975, J - 2)
        ok = np.allclose(e.ci, (e.psi - tq * e.std_error, e.psi + tq * e.std_error))
        results.append((f"{name} t_(J-2) interval", ok, f"{e.ci}"))
    print(f"  {name}: source={e.variance_source} support={e.support.label} scale={e.interval_scale}")
print("band:", res.simultaneous)
for nm, good, detail in results:
    print(("PASS " if good else "FAIL ") + nm + ("" if good else "  " + detail))
print(f"{sum(g for _, g, _ in results)}/{len(results)} pass")
