"""X151-F7 and X147-F6: a text weight column fits silently (cast to float); a text outcome raises a raw ValueError, plain and case-control."""
import traceback, warnings; warnings.simplefilter("ignore")
import numpy as np
from sklearn.linear_model import LogisticRegression as LR
from cleverly import ATE, CausalStudy, PointTreatment, CaseControl
from cleverly.datasets import make_binary_outcome
f, _ = make_binary_outcome(n=800, seed=2)
D = dict(outcome="Y", treatment="A", adjustment=("W1", "W2", "W3"))
K = dict(outcome_learner=LR(), treatment_learner=LR(), cross_fit=False, random_state=0)
g = f.assign(w=np.array(["1"] * 800)); g2 = f.assign(w=np.where(np.arange(800) % 2, "2", "0.5"))
print("dtype", g.w.dtype)
for frame in (g, g2):
    r = CausalStudy(frame, design=PointTreatment(**D, weights="w")).estimate(ATE(), **K)
    print("string weights fit", r["ate"].psi, r["ate"].std_error, r["ate"].support.label)
r = CausalStudy(g2.assign(w=g2.w.astype(float)), design=PointTreatment(**D, weights="w")).estimate(ATE(), **K)
print("numeric equivalent", r["ate"].psi, r["ate"].std_error)
# outcome strings, plain and case-control
s = f.assign(Y=f.Y.map({0.0: "no", 1.0: "yes"}))
for name, extra in (("plain", {}), ("case-control", {"case_control": CaseControl(prevalence=0.3)})):
    try:
        CausalStudy(s, design=PointTreatment(**D, **extra)).estimate(ATE(), **K)
    except Exception as ex:
        tb = traceback.extract_tb(ex.__traceback__)
        print(name, type(ex).__name__, ex, [f"{t.filename.split('src/')[-1]}:{t.lineno}" for t in tb if "/src/cleverly/" in t.filename][-4:])
