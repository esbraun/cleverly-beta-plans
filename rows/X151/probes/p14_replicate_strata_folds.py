"""X151-F9: cross-fitted psi and the resolved fold count with and without replicates= and strata= (BRR, 16 strata of 2 PSUs)."""
import warnings
import numpy as np
from scipy.linalg import hadamard
from sklearn.linear_model import LogisticRegression as LR
from cleverly import ATE, CausalStudy, PointTreatment, ReplicateDesign
from cleverly.datasets import make_binary_outcome
f, _ = make_binary_outcome(n=1600, seed=11); f["w"] = np.random.default_rng(0).uniform(0.5, 2, 1600)
psu = np.arange(1600) % 32; f["psu"], f["st"] = psu, psu // 2
half = hadamard(32)[:, 1:17][:, psu // 2].T > 0
cols = [f"b{r}" for r in range(32)]
for r, c in enumerate(cols): f[c] = f.w * np.where((psu % 2 == 0) == half[:, r], 2.0, 0.0)
D = dict(outcome="Y", treatment="A", adjustment=("W1", "W2", "W3"), weights="w", cluster="psu")
K = dict(outcome_learner=LR(max_iter=1000), treatment_learner=LR(max_iter=1000), cross_fit=True, random_state=0, outcome_by_arm=True)
for name, extra in (("no replicates", {}), ("BRR strata=", {"replicates": ReplicateDesign(columns=tuple(cols), type="BRR", strata="st", degf=16)}), ("BRR no strata", {"replicates": ReplicateDesign(columns=tuple(cols), type="BRR")})):
    with warnings.catch_warnings(record=True) as ws:
        warnings.simplefilter("always")
        r = CausalStudy(f, design=PointTreatment(**D, **extra)).estimate(ATE(), **K)
    sp = r.split_plan
    nf = (getattr(sp, "n_folds", None), getattr(sp, "requested_n_folds", None))
    print(f"{name:15s} psi {r['ate'].psi:.6f} n_folds {nf} warnings {[type(w.message).__name__ + ': ' + str(w.message)[:90] for w in ws][:3]}")
