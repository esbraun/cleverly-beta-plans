"""Reproduce the five findings. Run with PYTHONPATH=<tree>/src; seeded, no test import."""
import dataclasses, io, pickle, sys, threading, tracemalloc, warnings
import numpy as np, pandas as pd, polars as pl, pyarrow as pa
from sklearn.linear_model import LinearRegression, LogisticRegression
import cleverly
from cleverly import ATE, CausalStudy, PointTreatment
from cleverly.data import CausalData
from cleverly.data.known_mechanism import KnownMechanism
from cleverly.survival import ContinuousSurvivalTMLE
from cleverly.survival.data import ContinuousSurvivalData
warnings.simplefilter("ignore")
print(cleverly.__file__)
N = 200
r = np.random.default_rng(1)
W1, W2 = r.normal(size=(2, N)); A = (r.random(N) < .5).astype(float)
c = dict(Y=A + W1 + r.normal(size=N), A=A, W1=W1, W2=W2, M=r.normal(size=N))
D = PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2"))
study = lambda f: CausalStudy(f, design=D)
def ate(s, **k):
    k = dict(outcome_learner=LinearRegression(), treatment_learner=LogisticRegression()) | k
    return s.identify(ATE()).estimate(**k, cross_fit=False, random_state=0).estimates["ate"].psi
def attempt(name, f):
    try: print(name, f())
    except Exception as e: print(name, "RAISES", type(e).__name__, str(e)[:110])

print("F1 ---- prepared containers")
W = np.column_stack([W1, W2])
def f1(build):
    y = c["Y"].copy(); x = build(y); s = study(x); p = ate(s); y[A == 1] = 0; return p, ate(s)
attempt("from_arrays", lambda: f1(lambda y: CausalData.from_arrays(y, A, W, covariate_names=["W1", "W2"])))
base = CausalData.from_arrays(c["Y"], A, W, covariate_names=["W1", "W2"])
attempt("with_outcome", lambda: f1(base.with_outcome))
attempt("replace", lambda: f1(lambda y: dataclasses.replace(base, outcome=y)))

print("F2 ---- attrs, arrow-backed")
def f2(attr, dtype, unused=True):
    f = pd.DataFrame({k: c[k] for k in (("Y", "A", "W1", "W2", "M") if unused else ("Y", "A", "W1", "W2"))})
    if unused: f["M"] = f["M"].astype(dtype)
    f.attrs["x"] = attr
    return float(study(f)._source.M.iloc[0]) if unused else study(f)._source
for a, n in ((lambda: 1, "lambda"), ({"unit": "mg"}, "dict"), (threading.Lock(), "lock")):
    for d in ("float64", "float64[pyarrow]"):
        attempt(f"{n} {d}", lambda: f2(a, d))
attempt("lambda arrow used only", lambda: f2(lambda: 1, "float64", False))

print("F3 ---- slices")
def f3(kind, size=2_000_000):
    big = np.arange(size, dtype=float)
    small = {k: c[k] for k in ("Y", "A", "W1", "W2")}
    if kind == "arrow": f = pa.table({**small, "M": pa.array(big).slice(0, N)})
    if kind == "polars": f = pl.DataFrame(small).with_columns(pl.Series("M", big).slice(0, N))
    if kind == "pandas-arrow":
        f = pd.DataFrame(small); f["M"] = pd.Series(pd.arrays.ArrowExtensionArray(pa.chunked_array([pa.array(big).slice(0, N)])))
    tracemalloc.start(); a0 = pa.total_allocated_bytes(); s = study(f); peak = tracemalloc.get_traced_memory()[1]; tracemalloc.stop()
    return dict(peak=peak, source_pickle=len(pickle.dumps(s._source)), study_pickle=len(pickle.dumps(s)))
for k in ("arrow", "pandas-arrow", "polars"): attempt(k, lambda: f3(k))

print("F4 ---- learners that write")
class T(LogisticRegression):
    def predict_proba(self, X): X -= 1; return super().predict_proba(X)
class O(LinearRegression):
    def predict(self, X): X -= 1; return super().predict(X)
class Of(LinearRegression):
    def fit(self, X, y, **k): X -= 1; y -= 5; return super().fit(X, y, **k)
for n, k in (("treatment", dict(treatment_learner=T())), ("outcome", dict(outcome_learner=O())), ("outcome fit writes y", dict(outcome_learner=Of()))):
    s = study(pd.DataFrame(c)); w = s.data.covariates.copy(); y = s.data.outcome.copy()
    attempt(n, lambda: (ate(s, **k), "dW", abs(s.data.covariates - w).max(), "dY", abs(s.data.outcome - y).max()))

print("F5 ---- object treatment")
f = pd.DataFrame({"t": r.exponential(size=N).round(2) + .1, "e": (r.random(N) < .7).astype(int), "W1": W1})
f["A"] = [np.array(t) for t in A]
def f5():
    x = ContinuousSurvivalData.from_frame(f, time="t", event="e", treatment="A", baseline=["W1"])
    f.A.iloc[0][...] = 9; return x.treatment[0], x.treatment.dtype
attempt("container", f5)
