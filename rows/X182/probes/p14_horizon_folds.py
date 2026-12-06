"""X182 probe 14 (findings-review gaps): A7, an LTMLE fit past the studied horizons (3 to 5 times)
reads experimental; allowlisted n_folds=2 on a T02 fit, the label it reads.
Run: PYTHONPATH=. .venv/bin/python <this file>
"""
import warnings, inspect
import numpy as np
from sklearn.linear_model import LogisticRegression as L
import cleverly as cl
from cleverly.datasets import make_longitudinal, make_binary_outcome
warnings.simplefilter("ignore")
print(inspect.signature(make_longitudinal))
for k in (3, 5, 6, 8):
    try:
        data = make_longitudinal(n=1500, n_time_points=k, seed=1) if "n_time_points" in str(inspect.signature(make_longitudinal)) else None
        frame, meta = data if isinstance(data, tuple) else (data, None)
        print(k, type(frame), getattr(frame, "columns", None)[:12] if hasattr(frame, "columns") else "")
    except Exception as e:
        print(k, "ERR", type(e).__name__, str(e)[:150])
b, _ = make_binary_outcome(n=2000, seed=11)
eff = cl.CausalStudy(b, design=cl.PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2", "W3"))).identify(cl.ATE(reference=0))
for nf in (2, 5, 10, 20):
    r = eff.estimate(outcome_learner=L(max_iter=500), treatment_learner=L(max_iter=500), n_folds=nf, random_state=1)
    print("n_folds", nf, r["ate"].support.label, r["ate"].support.row)
