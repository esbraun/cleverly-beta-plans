"""X149 probe 05: replicate-weight variances by hand (linearized and refit), through the study API.

Run from the cleverly-tmle clone.
"""

from __future__ import annotations

import math
import warnings

import numpy as np
import pandas as pd
from scipy import stats
from scipy.linalg import hadamard
from scipy.special import expit
from sklearn.linear_model import LogisticRegression

from cleverly import CausalStudy, CounterfactualMean, Inference, PointTreatment, ReplicateDesign

warnings.simplefilter("ignore")
results = []


def check(name, got, want, tol=1e-9):
    g, w = np.asarray(got, float), np.asarray(want, float)
    ok = g.shape == w.shape and bool(np.all(np.abs(g - w) <= tol * (1 + np.abs(w))))
    results.append((name, ok, f"got={g.ravel()[:4]} want={w.ravel()[:4]}"))


rng = np.random.default_rng(5)
n = 1600
w1, w2 = rng.normal(size=n), rng.normal(size=n)
a = rng.binomial(1, expit(0.4 * w1))
y = rng.binomial(1, expit(-0.3 + 0.6 * a + 0.7 * w1 - 0.3 * w2)).astype(float)
sw = rng.uniform(0.5, 2.0, size=n)
frame = pd.DataFrame({"Y": y, "A": a, "W1": w1, "W2": w2, "sampling_weight": sw})
psu = np.arange(n) % 32
frame["stratum"], frame["psu"] = psu // 2, psu
half = hadamard(32)[:, 1:17][:, psu // 2].T > 0
brr = []
for r in range(32):
    keep = (psu % 2 == 0) == half[:, r]
    frame[f"brr{r}"] = sw * np.where(keep, 2.0, 0.0)
    brr.append(f"brr{r}")
# JK1: delete one PSU, reweight the others by G/(G-1)
jk = []
for g in range(32):
    frame[f"jk{g}"] = sw * np.where(psu == g, 0.0, 32 / 31)
    jk.append(f"jk{g}")
# Fay rho = 0.5 from the BRR pattern
fay = []
for r in range(32):
    keep = (psu % 2 == 0) == half[:, r]
    frame[f"fay{r}"] = sw * np.where(keep, 1.5, 0.5)
    fay.append(f"fay{r}")

learners = dict(
    outcome_learner=LogisticRegression(max_iter=1000),
    treatment_learner=LogisticRegression(max_iter=1000),
)


def fit(design, variance="linearized"):
    study = CausalStudy(
        frame,
        design=PointTreatment(
            outcome="Y", treatment="A", adjustment=("W1", "W2"), weights="sampling_weight", cluster="psu", replicates=design
        ),
    )
    return study.estimate(
        CounterfactualMean(),
        method="tmle",
        cross_fit=False,
        replicate_variance=variance,
        outcome_by_arm=True,
        random_state=0,
        **learners,
    )


for label, cols, design, scale in (
    ("BRR", brr, ReplicateDesign(columns=tuple(brr), type="BRR", strata="stratum", degf=16), 1 / 32),
    ("JK1", jk, ReplicateDesign(columns=tuple(jk), type="JK1"), 31 / 32),
    ("Fay", fay, ReplicateDesign(columns=tuple(fay), type="Fay", rho=0.5, strata="stratum", degf=16), 1 / (32 * 0.25)),
):
    res = fit(design)
    print(label, "estimates:", list(res.estimates))
    M = np.column_stack([frame[c].to_numpy() / sw for c in cols])
    for name in list(res.estimates)[:3]:
        e = res.estimates[name]
        ic = np.asarray(e.influence_curve)
        t = M.T @ ic / ic.size
        c = ic.mean()
        var = scale * np.sum((t - c) ** 2)
        check(f"{label} {name} linearized variance", e.std_error**2, var, tol=1e-8)
        df = e.reference_df
        tq = stats.t.ppf(0.975, df)
        if e.interval_scale == "identity":
            check(f"{label} {name} t interval on df={df}", e.ci, (e.psi - tq * e.std_error, e.psi + tq * e.std_error))
        else:
            print(f"  {label} {name}: interval_scale={e.interval_scale}, df={df}, support={e.support.label}")
        print(f"  {label} {name}: df={df} source={e.variance_source} support={e.support.label}")

# refit route on BRR: refit the in-sample TMLE once per column on weights m_r * w
res = fit(ReplicateDesign(columns=tuple(brr), type="BRR", strata="stratum", degf=16), variance="refit")
base = fit(ReplicateDesign(columns=tuple(brr), type="BRR", strata="stratum", degf=16))
name = "ey[1]" if "ey[1]" in res.estimates else list(res.estimates)[0]
psi0 = base.estimates[name].psi
thetas = []
for col in brr:
    sub = frame.copy()
    sub["sampling_weight"] = frame[col]
    keep = sub["sampling_weight"] > 0
    st = CausalStudy(
        sub.loc[keep].reset_index(drop=True),
        design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2"), weights="sampling_weight"),
    )
    thetas.append(st.estimate(CounterfactualMean(), method="tmle", cross_fit=False, outcome_by_arm=True, random_state=0, **learners).estimates[name].psi)
thetas = np.array(thetas)
check(f"BRR refit {name} variance by hand", res.estimates[name].std_error ** 2, np.sum((thetas - psi0) ** 2) / 32, tol=1e-6)

for nm, good, detail in results:
    print(("PASS " if good else "FAIL ") + nm + ("" if good else "  " + detail))
print(f"{sum(g for _, g, _ in results)}/{len(results)} pass")

for nm, e in base.estimates.items():
    print("support reason", nm, e.support.label, "|", e.support.reason)
