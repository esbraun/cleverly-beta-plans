"""X177 probe 09: C2 invariances and path agreement (exact, in-sample L0 learners).

Row order, column order, non-default index and covariate scale/shift (SMDs are scale-free);
arm relabelling flips the SMD sign; study API against the direct class; pickle round trip of
the three result objects; repeated call identical; n_jobs=1 against n_jobs=4 (cross-fitted).
"""
from __future__ import annotations

import pickle
import warnings

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression

from cleverly import ATE, CausalStudy, PointTreatment
from cleverly.estimators import TMLE
from cleverly.sensitivity import covariate_balance, positivity_report

warnings.simplefilter("ignore")
rng = np.random.default_rng(3)
n = 1500
w1, w2 = rng.normal(size=(2, n))
a = (rng.random(n) < 1 / (1 + np.exp(-(1.4 * w1 - 0.7 * w2)))).astype(float)
f = pd.DataFrame({"W1": w1, "W2": w2, "A": a, "Y": a + w1 + rng.normal(size=n)})


def fit(frame, **kw):
    return TMLE(outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(C=1e8, max_iter=5000, tol=1e-12),
                cross_fit=kw.pop("cross_fit", False), g_bounds=(0.03, 0.97), random_state=0, **kw).fit(
        frame, outcome="Y", treatment="A").single()


def table(res):
    b = covariate_balance(res, draws=0).to_frame().set_index("covariate")
    return b[["smd_unweighted", "smd_weighted"]].sort_index()


def curve(res):
    return res.diagnostics.truncation_curve().to_frame().set_index(["bound", "estimand"])["psi"].sort_index()


base = fit(f)
B, C, P = table(base), curve(base), positivity_report(base)


def cmp(label, res, flip=1.0):
    b, c, p = table(res), curve(res), positivity_report(res)
    db = float(np.abs(b.values - flip * B.values).max())
    dc = float(np.abs(c.values - (C.values if flip == 1 else c.values)).max())
    print(f"{label:32s} max|dSMD|={db:.2e} max|dcurve|={dc:.2e} truncated {p.truncated['count']} vs {P.truncated['count']}")


perm = rng.permutation(n)
cmp("row order", fit(f.iloc[perm]))
cmp("column order", fit(f[["W2", "Y", "A", "W1"]]))
g = f.copy(); g.index = np.arange(n) * 7 + 3; cmp("non-default index", fit(g))
g = f.copy(); g["W1"] = 100 * g["W1"] + 5; cmp("W1 scale and shift (SMD)", fit(g))
g = f.copy(); g["A"] = 1 - g["A"]; r = fit(g)
print("arm relabel: ATE", round(base.estimates["ate"].psi, 8), "->", round(r.estimates["ate"].psi, 8),
      "SMD flip max|d|", float(np.abs(table(r).values + B.values).max()))
# study API vs direct
st = CausalStudy(f, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2")))
rs = st.identify(ATE()).estimate(outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(C=1e8, max_iter=5000, tol=1e-12),
                                 cross_fit=False, g_bounds=(0.03, 0.97), random_state=0)
print("study API vs class: SMD", float(np.abs(table(rs).values - B.values).max()))
# pickle
for name, obj in (("CovariateBalance", covariate_balance(base, draws=0)), ("TruncationCurve", base.diagnostics.truncation_curve()), ("PositivityReport", P)):
    try:
        back = pickle.loads(pickle.dumps(obj))
        same = back.summary().__str__() == obj.summary().__str__()
        print(f"pickle {name}: ok, summary identical {same}")
    except Exception as e:  # noqa: BLE001
        print(f"pickle {name}: {type(e).__name__}: {e}")
# n_jobs
x1 = TMLE(outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(), q_bounds=(-30.0, 30.0), random_state=0, n_jobs=1).fit(f, outcome="Y", treatment="A").single()
x4 = TMLE(outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(), q_bounds=(-30.0, 30.0), random_state=0, n_jobs=4).fit(f, outcome="Y", treatment="A").single()
b1, b4 = covariate_balance(x1, random_state=0).to_frame(), covariate_balance(x4, random_state=0).to_frame()
print("n_jobs 1 vs 4: balance frames equal", b1.equals(b4), "curves equal", x1.diagnostics.truncation_curve().to_frame().equals(x4.diagnostics.truncation_curve().to_frame()))
# global state
st0 = np.random.get_state()[1][:3].tolist()
covariate_balance(x1, random_state=0)
print("global NumPy RNG untouched", st0 == np.random.get_state()[1][:3].tolist())
