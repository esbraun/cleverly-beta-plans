"""9y Q-eq (plan-9y section 5): X143's C12 point MTP law at 30k x 100, LogisticRegression on every
column, the to_frame() numbers saved for an exact comparison.

usage (from external-review/library-audit-2026-12-06; PYTHONPATH=<src>:$PWD:<X143 part5 dir>;
OMP/OPENBLAS/MKL_NUM_THREADS=1): python q_eq.py OUT.npz
"""
import sys, warnings
warnings.simplefilter("ignore")
import numpy as np
import cleverly, p5_law
from sklearn.linear_model import LogisticRegression
from cleverly.interventions import Shift, Support
from harness import data

frame, truth = data.make("point", n=30_000, p=100, outcome="binary", treatment="continuous")
declared = dict(truth.design); declared["treatment_support"] = Support(p5_law.lower, p5_law.upper)
target = cleverly.ModifiedTreatmentPolicyEffect(policies=(Shift(0.5, cap=None, name="half"), Shift(1.0, cap=None, name="one")))
study = cleverly.CausalStudy(frame, design=cleverly.PointTreatment(**declared))
r = study.estimate(target, outcome_learner=LogisticRegression(max_iter=200), treatment_learner=LogisticRegression(max_iter=200), random_state=0)
num = r.to_frame().select_dtypes("number")
np.savez(sys.argv[1], values=num.to_numpy(dtype=float), columns=np.array(num.columns, dtype=str))
print(num.to_string())
