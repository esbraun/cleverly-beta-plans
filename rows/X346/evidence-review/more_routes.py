"""Routes the challenge did not run: declarations held as lists, and in-place frame edits in other families."""
import warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
import cleverly as cl
from cleverly import ATE, CausalStudy, LongitudinalTreatment, PointTreatment, RegimeMean
from cleverly.datasets import make_linear_ate, make_longitudinal
psi = lambda r: [round(float(e.psi), 6) for e in list(r.estimates.values())[:2]]
def show(tag, a, b): print(f"{tag:58s} {a} -> {b}  {'MOVES' if a != b else 'same'}")
def go(tag, fn):
    try: fn(tag)
    except Exception as e: print(f"{tag:58s} {type(e).__name__}: {str(e)[:160]}")
f, _ = make_linear_ate(n=600, seed=3); f["D"] = (np.random.default_rng(0).random(600) < 0.85).astype(int); f.loc[f.D == 0, "Y"] = np.nan
g, _ = make_linear_ate(n=600, seed=3); g["sc"] = 0.5 * g["W1"]
W = ["W1", "W2", "W3", "W4"]
K = dict(outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(), cross_fit=False, random_state=0)
def missing(tag):
    d = f.copy(); s = CausalStudy(d, design=PointTreatment(outcome="Y", treatment="A", adjustment=tuple(W), missingness="D")); q = s.identify(ATE())
    k = dict(K, missingness_learner=LogisticRegression()); a = psi(q.estimate(**k)); d.loc[d.A == 1, "Y"] = 0.0; d.loc[:200, "D"] = 1; d.loc[:, "W1"] = 0.0; show(tag, a, psi(q.estimate(**k)))
go("missing outcomes, frame edited", missing)
def weights(tag):
    d = g.copy(); d["w"] = 1.0 + np.abs(d.W2); d["c"] = np.arange(600) // 4
    s = CausalStudy(d, design=PointTreatment(outcome="Y", treatment="A", adjustment=tuple(W), weights="w", cluster="c")); q = s.identify(ATE()); a = psi(q.estimate(**K)), float(q.estimate(**K).estimates["ate"].variance)
    d.loc[:300, "w"] = 9.0; d.loc[:, "c"] = 0; d.loc[:300, "Y"] = 0.0; show(tag, a, (psi(q.estimate(**K)), float(q.estimate(**K).estimates["ate"].variance)))
go("weights and clusters, frame edited", weights)
def lists(tag):
    adj = list(W); des = PointTreatment(outcome="Y", treatment="A", adjustment=adj); s = CausalStudy(g, design=des); q = s.identify(ATE()); r = q.estimate(**K); a = psi(r), str(s.design.adjustment), hash(r.summary().__str__())
    adj.remove("W1"); show(tag, a, (psi(q.estimate(**K)), str(s.design.adjustment), hash(r.summary().__str__())))
go("adjustment given as a list, list edited", lists)
L, _ = make_longitudinal(n=500, seed=12)
LK = dict(outcome_learner=LogisticRegression(), pseudo_learner=LinearRegression(), treatment_learner=LogisticRegression(), censoring_learner=LogisticRegression(), random_state=5, n_folds=2, simultaneous=False)
def longi(tag):
    d = L.copy(); tv = [[], ["L2"]]; des = LongitudinalTreatment(outcome="Y", treatment=["A1", "A2"], baseline=["W1", "W2"], time_varying=tv, censoring=["C1", "C2"])
    s = CausalStudy(d, design=des); q = s.identify(RegimeMean({"a": [1, 1], "n": [0, 0]})); r = q.estimate(**LK); a = psi(r), str(s.design.time_varying)
    tv[1].clear(); d.loc[:200, "Y"] = 0; d.loc[:, "L2"] = 0.0; d.loc[:100, "A1"] = 0; show(tag, a, (psi(q.estimate(**LK)), str(s.design.time_varying)))
    show(tag + ", refit", a[0], psi(r.estimator.refit(r.data)) if hasattr(r.estimator, "refit") else a[0])
go("longitudinal, frame and time_varying lists edited", longi)
def repeated(tag):
    from cleverly.datasets import make_point_survival
    d, _ = make_point_survival(n=600, seed=3, n_times=3, layout="wide", time_varying=True); y = ["Y1", "Y2", "Y3"]
    des = LongitudinalTreatment(outcome=y, treatment="A", baseline=["W1", "W2"], time_varying=[[], ["L2"], ["L3"]], censoring=["C1", "C2", "C3"])
    s = CausalStudy(d, design=des); q = s.identify(RegimeMean({"a": 1})); k = dict(LK, cross_fit=False); k.pop("n_folds"); r = q.estimate(**k)
    a = psi(r), str(r.identified_effect._study.design.outcome); y.pop(); show(tag, a, (psi(q.estimate(**k)), str(r.identified_effect._study.design.outcome)))
go("repeated outcome given as a list, list edited", repeated)
def surv(tag):
    from cleverly.survival import ContinuousSurvivalTMLE
    from cleverly.survival.data import ContinuousSurvivalData
    rng = np.random.default_rng(1); n = 400; d = pd.DataFrame(dict(x=rng.normal(size=n), a=rng.integers(0, 2, n))); d["t"] = rng.exponential(1 / np.exp(0.3 * d.x - 0.4 * d.a)); c = rng.exponential(3, n); d["e"] = (d.t <= c).astype(int); d["t"] = np.minimum(d.t, c)
    import inspect
    data = ContinuousSurvivalData.from_frame(d, time="t", event="e", treatment="a", baseline=["x"]); keep = {k: np.array(v) for k, v in vars(data).items() if isinstance(v, np.ndarray)}
    d.loc[:200, "a"] = 0; d.loc[:200, "t"] = 9.0; d.loc[:, "x"] = 0.0; d.loc[:, "e"] = 1
    print(f"{tag:58s} moved: {[k for k, v in keep.items() if not np.array_equal(v, getattr(data, k))]}")
go("exact-time survival container, frame edited", surv)
def mediation(tag):
    rng = np.random.default_rng(2); n = 400; d = pd.DataFrame(dict(W=rng.normal(size=n), A=rng.integers(0, 2, n))); d["M"] = (rng.random(n) < 0.3 + 0.4 * d.A).astype(int); d["Y"] = d.A + d.M + d.W + rng.normal(size=n)
    data = MEDIATION(d); keep = {k: np.array(v) for k, v in vars(data).items() if isinstance(v, np.ndarray)}
    d.loc[:200, ["A", "M"]] = 0; d.loc[:, "Y"] = 0.0; d.loc[:, "W"] = 0.0
    print(f"{tag:58s} moved: {[k for k, v in keep.items() if v.dtype.kind != 'O' and not np.array_equal(v, getattr(data, k), equal_nan=True)]}")
def MEDIATION(d):
    from cleverly.data.mediation_data import MediationData
    return MediationData.from_design(d, outcome="Y", treatment="A", covariates=["W"], mediators=["M"], confounder=None)
go("mediation container, frame edited", mediation)
def score(tag):
    d = {c: g[c].to_numpy().copy() for c in g.columns}; import polars as pl
    from cleverly import ATE
    s = CausalStudy(pl.DataFrame(d), design=PointTreatment(outcome="Y", treatment="A", adjustment=tuple(W))); before = float(np.sum(s._source["sc"].to_numpy())); d["sc"][:] *= 3; show(tag, before, float(np.sum(s._source["sc"].to_numpy())))
    p = g.copy(); s = CausalStudy(p, design=PointTreatment(outcome="Y", treatment="A", adjustment=tuple(W))); b = float(np.sum(s._source["sc"])); p.loc[:, "sc"] = 7.0; show(tag + ", pandas .loc", b, float(np.sum(s._source["sc"])))
go("external score column", score)
