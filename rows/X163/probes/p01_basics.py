"""X163 probe 01: doc example, truth, invariances and path agreement (in-sample, GLM learners)."""
import warnings, time, io, tempfile, os
import numpy as np, pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
import cleverly
from cleverly import CausalStudy, LongitudinalTreatment, RegimeContrast, RegimeMean
from cleverly.datasets import make_longitudinal
from cleverly.longitudinal import LTMLE

warnings.simplefilter("ignore")
frame, truth = make_longitudinal(n=4000, seed=11)
print("truth", truth if not hasattr(truth, "__dict__") else vars(truth))
kw = dict(outcome_learner=LinearRegression(), pseudo_learner=LinearRegression(),
          treatment_learner=LogisticRegression(max_iter=1000), censoring_learner=LogisticRegression(max_iter=1000))
spec = dict(outcome="Y", treatment=["A1", "A2"], baseline=["W1", "W2"], time_varying=[[], ["L2"]], censoring=["C1", "C2"])

def fit(df, n_folds=1, **extra):
    est = LTMLE({"always": 1, "never": 0}, reference="never", n_folds=n_folds, random_state=0, **kw, **extra)
    return est.fit(df, **spec)

base = fit(frame)
#print(base.summary())
keys = list(base.keys()); print("keys", keys)
def vals(r): return np.array([r[k].psi for k in keys]), np.array([r[k].std_error for k in keys])
b_est, b_se = vals(base)

def cmp(name, r, tol=1e-9):
    e, s = vals(r)
    d = max(np.max(np.abs(e - b_est)), np.max(np.abs(s - b_se)))
    print(f"{name:40s} maxdiff={d:.2e} {'OK' if d < tol else 'DIFF'}")

perm = np.random.default_rng(1).permutation(len(frame))
cmp("row order", fit(frame.iloc[perm]))
cmp("non-default index", fit(frame.set_index(pd.Index(np.arange(len(frame)) * 7 + 3))))
cmp("column order", fit(frame[frame.columns[::-1]]))
f32 = frame.copy(); f32[["W1", "W2", "L2"]] = f32[["W1", "W2", "L2"]].astype("float32")
cmp("float32 covariates (asymptotic-ish)", fit(f32), tol=1e-4)
ren = frame.rename(columns={"W1": "w.1", "L2": "L 2"})
try:
    r = LTMLE({"always": 1, "never": 0}, reference="never", n_folds=1, random_state=0, **kw).fit(
        ren, **{**spec, "baseline": ["w.1", "W2"], "time_varying": [[], ["L 2"]]})
    cmp("dotted/space column names", r)
except Exception as e:
    print("dotted names ERROR", type(e).__name__, e)
# symmetry: reference swap
r2 = LTMLE({"always": 1, "never": 0}, reference="always", n_folds=1, random_state=0, **kw).fit(frame, **spec)
print("keys swapped ref", list(r2.keys()))
# study path
study = CausalStudy(frame, design=LongitudinalTreatment(outcome="Y", treatment=("A1", "A2"), baseline=("W1", "W2"),
                     time_varying=((), ("L2",)), censoring=("C1", "C2")))
sr = study.estimate(RegimeContrast({"always": 1, "never": 0}, reference="never"), n_folds=3, random_state=0, **kw)
print("study result type", type(sr).__name__, "keys", list(sr.keys()) if hasattr(sr, "keys") else None)
dr = fit(frame, n_folds=3)
k = "ate_regimen[always vs never]"
print("study vs direct n_folds=3 diff", sr[k].psi - dr[k].psi, sr[k].std_error - dr[k].std_error, sr[k].ci, dr[k].ci, sr[k].support.label, dr[k].support.label)
# to_frame vs attributes
tf = base.to_frame(); print(tf.head(10).to_string())
# save/load
with tempfile.TemporaryDirectory() as d:
    p = os.path.join(d, "r.cleverly"); base.save(p); rl = cleverly.load(p); cmp("save/load", rl)
# keep_learners
cmp("keep_learners=True", fit(frame, keep_learners=True))
# repeat determinism
cmp("same seed again", fit(frame))
# cross-fit n_jobs
cf1 = fit(frame, n_folds=5); cf4 = fit(frame, n_folds=5, n_jobs=4)
e1, s1 = vals(cf1); e4, s4 = vals(cf4)
print("crossfit n_jobs 1 vs 4 maxdiff", np.max(np.abs(e1 - e4)), np.max(np.abs(s1 - s4)))
cf1b = fit(frame, n_folds=5); print("crossfit repeat", np.max(np.abs(vals(cf1b)[0] - e1)))
# frame not mutated
f0 = frame.copy(); fit(frame); print("frame unmutated", f0.equals(frame))
