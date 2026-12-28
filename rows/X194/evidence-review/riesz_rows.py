"""X194 labels, X255 refusals, and X297 bounds against counted optimizer calls."""
import warnings; warnings.simplefilter("ignore")
import numpy as np
from sklearn.linear_model import LogisticRegression, LinearRegression
from cleverly import *
import cleverly
from cleverly.riesz import DirectRiesz, AnalyticRepresenter
from cleverly.datasets import make_binary_outcome
from cleverly.riesz import min_distance as md
import cleverly.riesz as rz
L = lambda: LogisticRegression(max_iter=1000)
def study(n, seed):
    d = make_binary_outcome(n=n, seed=seed); f = getattr(d, "frame", None); f = d[0] if f is None and isinstance(d, tuple) else (f if f is not None else d)
    return CausalStudy(f, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2", "W3")))
s = study(2000, 11)
for q in (ATE(), cleverly.RiskRatio(), cleverly.OddsRatio()):
    r = s.identify(q).estimate(method="riesz_tmle", outcome_learner=L(), random_state=7)
    for k, e in r.estimates.items(): print("X194", type(q).__name__, k, getattr(e.support, "label", e.support), getattr(e.support, "row", None), e.inference, e.ci is not None)
calls = [0]; orig = md.coordinate_descent
def counted(*a, **k): calls[0] += 1; return orig(*a, **k)
md.coordinate_descent = counted
for n, seed, folds, rep in ((300, 1, 2, 1), (300, 2, 5, 2), (150, 3, 3, 1), (1000, 4, 2, 1)):
    e = study(n, seed).identify(ATE())
    for kw in ({}, dict(penalty=1.25), dict(tuning="appendix"), dict(tuning="appendix", max_iter=1), dict(tuning="appendix", max_iter=2), dict(tuning="appendix", penalty=1.25), dict(tuning="appendix", penalty=1.25, max_iter=1), dict(tuning="appendix", penalty=1.25, max_iter=2), dict(inner_folds=3)):
        opt = dict(method=RieszTMLEMethod(representer=DirectRiesz(**kw), models=ModelSpec(outcome_learner=L()), cross_fitting=CrossFitting(n_folds=folds, repeats=rep), runtime=Runtime(random_state=0)))
        try:
            p = e.planned_fits(**opt).to_frame(); row = p[p["role"] == "representer"] if "role" in p else p[p.iloc[:, 0] == "representer"]
            calls[0] = 0; e.estimate(**opt)
            lo = row["min_fits"].fillna(row["fits"]).sum() if "min_fits" in row else None
            hi = row["fits"].sum(); ok = (lo is None or lo <= calls[0]) and calls[0] <= hi
            print("X297", n, folds, rep, kw, "plan", lo, hi, "called", calls[0], "ok" if ok else "OUTSIDE", str(row.iloc[0].get("why", ""))[:60])
        except Exception as x: print("X297", n, folds, kw, type(x).__name__, str(x)[:150])
