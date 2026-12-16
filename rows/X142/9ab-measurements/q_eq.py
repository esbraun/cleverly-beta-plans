"""9ab Q-eq (plan-9ab section 5): X143's C12d vector point MTP law at 30k x 100 (as
diag_fitmem_abs.py vec), LogisticRegression(max_iter=200) on every column; the to_frame()
numbers saved for an exact comparison.

usage (from external-review/library-audit-2026-12-06; PYTHONPATH=<src>:$PWD:<X143 part5 dir>;
OMP/OPENBLAS/MKL_NUM_THREADS=1): python q_eq.py OUT.npz
"""
import sys, warnings
warnings.simplefilter("ignore")
import numpy as np
import cleverly, p5_law
from sklearn.linear_model import LogisticRegression
from cleverly.interventions import JointPolicy, Shift, Support
from harness import data

frame, truth = data.make("point", n=30_000, p=100, outcome="binary", treatment="binary")
rng = np.random.default_rng(11)
frame = frame.rename(columns={truth.design["treatment"]: "F"})
frame["F"] = frame["F"].astype(float)
frame["D"] = p5_law.dose_mean(frame) + 0.5 * frame["F"] + np.clip(rng.standard_normal(len(frame)), -4.0, 4.0)
declared = dict(truth.design)
declared.update(treatment=["F", "D"], continuous_treatment=["D"],
                treatment_support={"D": Support(p5_law.lower, p5_law.upper)})
declared.pop("treatment_kind", None)
target = cleverly.ModifiedTreatmentPolicyEffect(policies=(
    JointPolicy("half", components={"D": Shift(0.5, cap=None)}, policy_kind="known"),
    JointPolicy("one", components={"D": Shift(1.0, cap=None)}, policy_kind="known")))
study = cleverly.CausalStudy(frame, design=cleverly.PointTreatment(**declared))
r = study.estimate(target, outcome_learner=LogisticRegression(max_iter=200),
                   treatment_learner=LogisticRegression(max_iter=200), random_state=0)
num = r.to_frame().select_dtypes("number")
np.savez(sys.argv[1], values=num.to_numpy(dtype=float), columns=np.array(num.columns, dtype=str))
print(num.to_string())
