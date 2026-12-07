"""X157 C3 remaining edges and C7 global state, point incremental and longitudinal IPSI."""
import sys, os, warnings, copy
sys.path.insert(0, os.path.dirname(__file__))
from _common import *
import _longlaw as law
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt

def run(label, fn):
    try:
        v = fn(); print(f"OK     {label}: {v}"); return v
    except Exception as x:
        print(f"RAISES {label}: {type(x).__name__}: {str(x)[:220]}")

T3 = [Incremental(1.0), Incremental(2.0)]
LR = dict(outcome_learner=LogisticRegression(C=1e6, max_iter=1000), treatment_learner=LogisticRegression(C=1e6, max_iter=1000), random_state=0)
def study(frame, **d):
    return cv.CausalStudy(frame, design=cv.PointTreatment(outcome="Y", treatment="A", adjustment=d.pop("adj", ("W1", "W2", "W3")), **d))
def psis(r):
    return {k: (round(float(v.psi), 5), round(float(v.std_error), 5), v.support.label) for k, v in r.estimates.items()}

f, g, Q = point_law(3000, seed=4)
# 1% treated
f1 = f.copy(); rng = np.random.default_rng(1); f1["A"] = rng.binomial(1, 0.01, len(f1))
run("1% treated, cross-fitted", lambda: psis(study(f1).estimate(cv.IncrementalMean(T3), **LR)))
# perfect separation
fs = f.copy(); fs["A"] = (fs.W1 > 0).astype(int)
run("perfect separation, in sample", lambda: psis(study(fs).estimate(cv.IncrementalMean(T3), cross_fit=False, **LR)))
run("perfect separation, support()", lambda: str(study(fs).estimate(cv.IncrementalMean(T3), cross_fit=False, **LR).diagnostics.support())[:300])
# NaN in treatment / covariate / outcome
for col in ("A", "W1", "Y"):
    fn = f.copy(); fn.loc[5, col] = np.nan
    run(f"NaN in {col}", lambda fn=fn: psis(study(fn).estimate(cv.IncrementalMean(T3), **LR)))
fi = f.copy(); fi.loc[5, "W1"] = np.inf
run("inf in W1", lambda: psis(study(fi).estimate(cv.IncrementalMean(T3), **LR)))
# nullable dtypes
fnl = f.copy(); fnl["A"] = fnl["A"].astype("Int64"); fnl["Y"] = fnl["Y"].astype("Int64")
run("Int64 A and Y", lambda: psis(study(fnl).estimate(cv.IncrementalMean(T3), cross_fit=False, **LR)))
fcat = f.copy(); fcat["A"] = pd.Categorical(np.where(f.A == 1, "b", "a"))
run("categorical A", lambda: psis(study(fcat).estimate(cv.IncrementalMean(T3), cross_fit=False, **LR)))
base = run("reference (numeric, in sample)", lambda: psis(study(f).estimate(cv.IncrementalMean(T3), cross_fit=False, **LR)))
# polars / arrow
try:
    import polars as pl
    run("polars input", lambda: psis(study(pl.from_pandas(f)).estimate(cv.IncrementalMean(T3), cross_fit=False, **LR)))
except ImportError:
    print("polars not installed")
try:
    import pyarrow as pa
    run("pyarrow Table", lambda: psis(study(pa.Table.from_pandas(f)).estimate(cv.IncrementalMean(T3), cross_fit=False, **LR)))
    run("Arrow-backed pandas", lambda: psis(study(f.convert_dtypes(dtype_backend="pyarrow")).estimate(cv.IncrementalMean(T3), cross_fit=False, **LR)))
except ImportError:
    print("pyarrow not installed")
# p > n
fp = f.iloc[:60].copy(); extra = pd.DataFrame(np.random.default_rng(2).normal(size=(60, 80)), columns=[f"X{i}" for i in range(80)]); fp = pd.concat([fp.reset_index(drop=True), extra], axis=1)
run("p > n (80 columns, 60 rows), in sample", lambda: psis(study(fp, adj=tuple(["W1", "W2", "W3"] + list(extra.columns))).estimate(cv.IncrementalMean(T3), cross_fit=False, **LR)))
# dotted / non-string column names
fd = f.rename(columns={"W1": "w.1", "W2": "w 2"})
run("dotted names", lambda: psis(study(fd, adj=("w.1", "w 2", "W3")).estimate(cv.IncrementalMean(T3), cross_fit=False, **LR)))
# float32
f32 = f.astype({"W1": "float32", "W2": "float32", "W3": "float32"})
run("float32 covariates", lambda: psis(study(f32).estimate(cv.IncrementalMean(T3), cross_fit=False, **LR)))

# C7 global state
def state():
    return dict(rng=np.random.get_state()[1][:5].tolist(), filters=len(warnings.filters), rc=copy.deepcopy(dict(plt.rcParams)), figs=plt.get_fignums())
np.random.seed(123); s0 = state()
r = study(f).estimate(cv.IncrementalMean(T3), **LR); str(r.summary()); fig = r.plot()
s1 = state()
print("point: RNG unchanged", s0["rng"] == s1["rng"], "| warning filters", s0["filters"], s1["filters"], "| rcParams changed keys", [k for k in s0["rc"] if s0["rc"][k] != s1["rc"][k]][:5], "| open figs", s1["figs"])
plt.close("all")
fl = law.sample(1500, 5, seed=2)
np.random.seed(123); s0 = state()
lr = cv.CausalStudy(fl, design=cv.LongitudinalTreatment(**law.design(5))).estimate(cv.IncrementalMean(T3), method="ipsi", treatment_learner=LogisticRegression(), outcome_learner=LogisticRegression(), pseudo_learner=LinearRegression(), random_state=0)
str(lr.summary())
s1 = state()
print("ipsi: RNG unchanged", s0["rng"] == s1["rng"], "| warning filters", s0["filters"], s1["filters"], "| rcParams changed", [k for k in s0["rc"] if s0["rc"][k] != s1["rc"][k]][:5])
# longitudinal censoring smoke: dropout with IPSI
fc = law.sample(3000, 5, seed=3, censor=True)
run("IPSI with dropout", lambda: psis(cv.CausalStudy(fc, design=cv.LongitudinalTreatment(**law.design(5, censor=True))).estimate(cv.IncrementalMean(T3), method="ipsi", treatment_learner=LogisticRegression(), outcome_learner=LogisticRegression(), pseudo_learner=LinearRegression(), censoring_learner=LogisticRegression(), random_state=0)))
# longitudinal Stochastic with labelled DataFrame (should reorder by level)
from cleverly.interventions import Stochastic
from cleverly.longitudinal import DynamicRegimen
