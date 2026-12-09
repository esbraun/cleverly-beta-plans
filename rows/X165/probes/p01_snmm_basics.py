"""X165 p01: StructuralNestedMean doc example, surfaces, path agreement, invariances."""
import warnings, tempfile, os
import numpy as np, pandas as pd
import cleverly
from cleverly.datasets import make_longitudinal
from cleverly.learners import GLM
from cleverly.longitudinal import StructuralNestedMean, snmm

warnings.simplefilter("ignore")
frame, _ = make_longitudinal(n=300, seed=0, censoring=False)
kw = dict(outcome="Y", treatment=["A1", "A2"], baseline=["W1", "W2"], time_varying=[[], ["L2"]])
def est(**o):
    a = dict(blip_features={1: ["W1"], 2: ["W1", "A1"]}, outcome_learner=GLM(family="binomial"),
             treatment_learner=GLM(family="binomial"), n_folds=2, random_state=0)
    a.update(o)
    return StructuralNestedMean({"always": 1, "never": 0}, reference="never", **a)
r = est().fit(frame, **kw)
print(r.blip(2))
f = r.to_frame(); print(f[["psi", "support"]].head(12))
print("keys", list(r.keys()))
print("status", r.inference_status if not callable(r.inference_status) else r.inference_status())
base = f["psi"].to_numpy()

# one-call form
r1 = snmm(frame, regimens={"always": 1, "never": 0}, reference="never",
          blip_features={1: ["W1"], 2: ["W1", "A1"]}, outcome_learner=GLM(family="binomial"),
          treatment_learner=GLM(family="binomial"), n_folds=2, random_state=0, **kw) if "regimens" in snmm.__code__.co_varnames else None
if r1 is not None:
    print("snmm == class:", np.max(np.abs(r1.to_frame()["psi"].to_numpy() - base)))

# repeat bit for bit
r2 = est().fit(frame, **kw)
print("repeat:", np.max(np.abs(r2.to_frame()["psi"].to_numpy() - base)))
# save/load
with tempfile.TemporaryDirectory() as d:
    p = os.path.join(d, "r.pkl"); r.save(p); rl = cleverly.load(p)
    print("save/load:", np.max(np.abs(rl.to_frame()["psi"].to_numpy() - base)), rl.to_frame()["support"].tolist() == f["support"].tolist())
# n_jobs
try:
    r4 = est(n_jobs=4).fit(frame, **kw)
    print("n_jobs=4:", np.max(np.abs(r4.to_frame()["psi"].to_numpy() - base)))
except TypeError as e:
    print("n_jobs not accepted:", e)
# invariances (deterministic GLM, folds keyed by rows -> use n_folds=1 GLM for exactness)
def gl(fr, **o):
    return est(n_folds=1, **o).fit(fr, **kw).to_frame()["psi"].to_numpy()
b1 = gl(frame)
perm = frame.sample(frac=1, random_state=1)
print("row order (in-sample GLM):", np.max(np.abs(gl(perm) - b1)))
print("col order:", np.max(np.abs(gl(frame[frame.columns[::-1]]) - b1)))
fi = frame.copy(); fi.index = fi.index * 7 + 1000
print("index:", np.max(np.abs(gl(fi) - b1)))
f32 = frame.copy(); f32[["W1", "W2", "L2"]] = f32[["W1", "W2", "L2"]].astype("float32")
print("float32:", np.max(np.abs(gl(f32) - b1)))
fn = frame.copy(); 
for c in ["A1", "A2", "Y"]: fn[c] = fn[c].astype("Int64")
print("Int64:", np.max(np.abs(gl(fn) - b1)))
# reference swap: contrast always vs never should be minus never vs always
rs = StructuralNestedMean({"always": 1, "never": 0}, reference="always", blip_features={1: ["W1"], 2: ["W1", "A1"]},
    outcome_learner=GLM(family="binomial"), treatment_learner=GLM(family="binomial"), n_folds=1, random_state=0).fit(frame, **kw)
ra = est(n_folds=1).fit(frame, **kw)
fa, fs = ra.to_frame(), rs.to_frame()
print(fa.set_index("estimand")["psi"])
print(fs.set_index("estimand")["psi"])
