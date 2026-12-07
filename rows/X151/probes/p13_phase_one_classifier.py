"""X151-F8: a classifier as phase_one_learner. planned_fits plans it; estimate raises scikit-learn's raw ValueError. Also X151-F7: a "1,200" weight string."""
import traceback, warnings; warnings.simplefilter("ignore")
import numpy as np
from sklearn.linear_model import LogisticRegression as LR
from cleverly import ATE, CausalStudy, PointTreatment
from cleverly.datasets import make_binary_outcome
import cleverly
f, _ = make_binary_outcome(n=1000, seed=3); rng = np.random.default_rng(3)
f["pi"] = np.where(f.Y == 1, 0.8, 0.3); f["C"] = (rng.random(1000) < f.pi).astype(float)
f.loc[f.C == 0, ["A", "W3"]] = np.nan
st = CausalStudy(f, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2", "W3"), phase_two="C", phase_one=("W1", "W2", "Y"), sampling_probability="pi"))
K = dict(outcome_learner=LR(), treatment_learner=LR(), cross_fit=False, random_state=0)
for name, fn in (("planned_fits", st.planned_fits), ("estimate", st.estimate)):
    try:
        out = fn(ATE(), phase_one_learner=LR(), **K); print(name, "OK", out if name == "planned_fits" else "")
    except Exception as ex:
        tb = traceback.extract_tb(ex.__traceback__)
        print(name, "CleverlyError" if isinstance(ex, cleverly.CleverlyError) else "RAW", type(ex).__name__, str(ex)[:200], [f"{t.filename.split('src/')[-1]}:{t.lineno}" for t in tb if "/src/cleverly/" in t.filename][-3:])
# string weights with a thousands separator
g = f.copy(); g["w"] = np.where(np.arange(1000) % 2, "1,200", "800")
try:
    CausalStudy(g.dropna(subset=["A"]), design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1","W2"), weights="w")).estimate(ATE(), **K)
except Exception as ex:
    print("weights '1,200':", "RAW" if not isinstance(ex, cleverly.CleverlyError) else "", type(ex).__name__, str(ex)[:120])
