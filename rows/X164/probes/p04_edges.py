"""X164 p04: edge cases, refusals, labels and planned_fits for SDR and Repeated (C3, C4, C5, C6).

Run from the cleverly-tmle root.  Each line prints the case and what the library did.
"""
from __future__ import annotations

import sys
import warnings

import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, ClassifierMixin, RegressorMixin
from sklearn.linear_model import LinearRegression, LogisticRegression

sys.path.insert(0, __file__.rsplit("/", 1)[0])
import _law5  # noqa: E402

import cleverly  # noqa: E402
from cleverly import Repeated  # noqa: E402
from cleverly.datasets import make_longitudinal_repeated  # noqa: E402
from cleverly.longitudinal import LTMLE, SDR  # noqa: E402

Y = Repeated(["Y1", "Y2", "Y3"])
ROLES = dict(treatment=["A1", "A2", "A3"], baseline=["W"], time_varying=[[], ["L2"], ["L3"]],
             censoring=["C1", "C2", "C3"])
REG = {"always": 1, "never": 0}
CALLS = {"fit": 0}


class CountLogit(ClassifierMixin, BaseEstimator):
    def __init__(self, max_iter=1000):
        self.max_iter = max_iter

    def fit(self, X, y, sample_weight=None):
        CALLS["fit"] += 1
        self.m_ = LogisticRegression(max_iter=self.max_iter).fit(X, y, sample_weight=sample_weight)
        self.classes_ = self.m_.classes_
        return self

    def predict_proba(self, X):
        return self.m_.predict_proba(X)

    def predict(self, X):
        return self.m_.predict(X)


class CountLinear(RegressorMixin, BaseEstimator):
    def fit(self, X, y, sample_weight=None):
        CALLS["fit"] += 1
        self.m_ = LinearRegression().fit(X, y, sample_weight=sample_weight)
        return self

    def predict(self, X):
        return self.m_.predict(X)


def L(counting=False):
    if counting:
        return dict(outcome_learner=CountLogit(), pseudo_learner=CountLinear(),
                    treatment_learner=CountLogit(), censoring_learner=CountLogit())
    return dict(outcome_learner=LogisticRegression(max_iter=1000), pseudo_learner=LinearRegression(),
                treatment_learner=LogisticRegression(max_iter=1000),
                censoring_learner=LogisticRegression(max_iter=1000))


def attempt(name, fn):
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        try:
            out = fn()
            msg = "ok"
            if out is not None:
                msg += f" -> {out}"
        except Exception as exc:  # noqa: BLE001
            msg = f"{type(exc).__name__}: {str(exc)[:220]}"
    kinds = sorted({type(w.message).__name__ for w in caught})
    print(f"[{name}] {msg}" + (f"  warnings={kinds}" if kinds else ""))


frame, truth = make_longitudinal_repeated(n=1500, seed=7)


def fit(df=None, est=SDR, regimens=REG, y=Y, roles=None, counting=False, **kw):
    kw.setdefault("n_folds", 1)
    return est(regimens, reference="never" if "never" in regimens else None, **L(counting), **kw).fit(
        frame if df is None else df, outcome=y, **(roles or ROLES))


def labels(r):
    return {k: v.support.label for k, v in r.estimates.items()}


# ---- labels
for nf in (1, 5):
    r = fit(n_folds=nf)
    print(f"labels n_folds={nf}:", sorted(set(labels(r).values())), {v.support.row for v in r.estimates.values()})
    band = r.simultaneous
    print("   band:", type(band).__name__, getattr(getattr(band, "support", None), "label", getattr(band, "support", None)))
r5 = SDR(REG, reference="never", n_folds=1, **L()).fit(_law5.draw(2000, 1), outcome=Repeated([f"Y{t}" for t in range(1, 6)]), **_law5.roles())
print("labels 5 nodes in sample:", sorted(set(labels(r5).values())))

# ---- planned_fits against counted learner calls (study API preview)
STUDY = cleverly.CausalStudy(frame, design=cleverly.LongitudinalTreatment(
    outcome=Y, treatment=tuple(ROLES["treatment"]), baseline=("W",), time_varying=((), ("L2",), ("L3",)),
    censoring=tuple(ROLES["censoring"])))
EST = cleverly.RegimeContrast(REG, reference="never")
for kw in ({"cross_fit": False}, {"n_folds": 5}, {"n_folds": 5, "repeats": 2}, {"cross_fit": False, "n_bootstrap": 3}):
    try:
        planned = STUDY.planned_fits(EST, method="sdr", **L(True), **kw)
        total = getattr(planned, "total", None)
        if total is None:
            total = int(planned.to_frame()["fits"].sum())
    except Exception as exc:  # noqa: BLE001
        total = f"{type(exc).__name__}: {exc}"[:160]
    CALLS["fit"] = 0
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        STUDY.estimate(EST, method="sdr", **L(True), **kw)
    print(f"planned_fits {kw}: planned={total} counted={CALLS['fit']}")

# ---- refusals and edges
attempt("Repeated length 2 vs 3 nodes", lambda: fit(y=Repeated(["Y1", "Y2"])))
attempt("Repeated column also a covariate", lambda: fit(roles={**ROLES, "time_varying": [[], ["L2", "Y1"], ["L3"]]}))
bad = frame.copy(); i = bad.index[(bad.C2 == 1).to_numpy()][0]; bad.loc[i, "Y2"] = np.nan
attempt("NaN Y2 on a row uncensored at 2", lambda: fit(df=bad))
bad = frame.copy(); bad.loc[bad.index[(bad.C1 == 1).to_numpy()][0], "Y1"] = np.inf
attempt("inf Y1", lambda: fit(df=bad))
attempt("alpha= refused", lambda: SDR(REG, alpha=0.1))
attempt("node_bounds= refused", lambda: SDR(REG, node_bounds=(0.1, 0.9)))
attempt("replicate_variance='refit'", lambda: fit(replicate_variance="refit"))
attempt("variance='policy_weighted' on repeated", lambda: fit(variance="policy_weighted", simultaneous=False))
attempt("classifier outcome, no pseudo learner", lambda: SDR(REG, reference="never", n_folds=1, outcome_learner=LogisticRegression(), treatment_learner=LogisticRegression(), censoring_learner=LogisticRegression()).fit(frame, outcome=Y, **ROLES))
r = fit()
attempt("rmst on repeated", lambda: r.rmst("always", 3))
attempt("curve(scale='risk')", lambda: r.curve(scale="risk"))
attempt("curve() default", lambda: r.curve().shape)
attempt("ratio('always','never') per horizon", lambda: r.ratio("ey_regimen[always @ t=2]", "ey_regimen[never @ t=2]"))
attempt("contrast over horizons (sum of ate)", lambda: r.contrast([k for k in r.estimates if k.startswith("ate")], [1.0, 1.0, 1.0]))
attempt("plot curve", lambda: (__import__("cleverly.plotting").plotting.curve(r)).__class__.__name__)
attempt("summary", lambda: len(str(r.summary())))
attempt("diagnostics.support()", lambda: r.diagnostics.support().to_frame().shape)
attempt("score_equations not_applicable", lambda: r.diagnostics.score_equations())
attempt("assess()", lambda: len(str(r.assess().summary())))
# string and boolean treatment labels
s = frame.copy()
for a in ROLES["treatment"]:
    s[a] = s[a].map({1.0: "yes", 0.0: "no"})
attempt("string treatment labels", lambda: sorted(fit(df=s, regimens={"always": "yes", "never": "no"}).estimates)[:2])
b = frame.copy()
for a in ROLES["treatment"]:
    b[a] = b[a].map({1.0: True, 0.0: False}).astype("boolean")
attempt("nullable boolean treatment", lambda: sorted(fit(df=b, regimens={"always": True, "never": False}).estimates)[:2])
# continuous repeated outcome whose horizons differ in range: range check per horizon
c = frame.copy()
c["Y1"] = c["Y1"] * 10.0; c["Y3"] = c["Y3"] * 0.1
def _cont():
    r = SDR(REG, reference="never", n_folds=1, outcome_learner=LinearRegression(), pseudo_learner=LinearRegression(),
            treatment_learner=LogisticRegression(), censoring_learner=LogisticRegression()).fit(c, outcome=Y, **ROLES)
    return {k: round(v.psi, 3) for k, v in r.estimates.items() if k.startswith("ey")}
attempt("continuous Y, per-horizon ranges", _cont)
# n below fold count, one regimen never followed, weights, clusters
attempt("n=8 with n_folds=10", lambda: fit(df=frame.head(8), n_folds=10))
nf = frame.copy(); m = (nf.A2 == 1).to_numpy()
nf.loc[m, ["C2", "C3"]] = 0; nf.loc[m, ["L3", "A3", "Y2", "Y3"]] = np.nan
attempt("no follower of 'always' at node 2", lambda: fit(df=nf))
w = frame.copy(); w["wt"] = np.random.default_rng(0).uniform(0.5, 2, len(w))
attempt("weights", lambda: sorted(set(labels(fit(df=w, roles={**ROLES, "weights": "wt"}, n_folds=5)).values())))
cl = frame.copy(); cl["cid"] = np.arange(len(cl)) // 10
attempt("clusters of 10 (150 clusters)", lambda: sorted(set(labels(fit(df=cl, roles={**ROLES, "id": "cid"}, n_folds=5)).values())))
cl1 = frame.copy(); cl1["cid"] = 0
attempt("one giant cluster", lambda: fit(df=cl1, roles={**ROLES, "id": "cid"}, n_folds=5))
# polars and pyarrow input
try:
    import polars as pl
    attempt("polars frame", lambda: round(fit(df=pl.from_pandas(frame)).estimates["ey_regimen[always @ t=3]"].psi, 6))
except ImportError:
    print("[polars] not installed")
try:
    import pyarrow as pa
    attempt("pyarrow table", lambda: round(fit(df=pa.Table.from_pandas(frame)).estimates["ey_regimen[always @ t=3]"].psi, 6))
except ImportError:
    print("[pyarrow] not installed")
print("reference pandas psi:", round(fit().estimates["ey_regimen[always @ t=3]"].psi, 6))
# one-node SDR against the point TMLE
one = frame[["W", "A1", "C1", "Y1"]].copy()
r1 = SDR(REG, reference="never", n_folds=1, **L()).fit(one, outcome="Y1", treatment=["A1"], baseline=["W"], censoring=["C1"])
pst = cleverly.CausalStudy(one[one.C1 == 1], design=cleverly.PointTreatment(outcome="Y1", treatment="A1", adjustment=("W",)))
try:
    pt = pst.estimate(cleverly.ATE(), outcome_learner=LogisticRegression(), treatment_learner=LogisticRegression(), cross_fit=False)
    print("point ATE (complete cases, ignores censoring):", round(pt.psi, 4))
except Exception as exc:  # noqa: BLE001
    print("point study raised", type(exc).__name__, str(exc)[:200])
e = r1.estimates["ate_regimen[always vs never]"]
print(f"one-node SDR ate {e.psi:.4f} (SE {e.std_error:.4f})")
