import sys, warnings
sys.path.insert(0, "C:/Users/erics/Documents/Projects/cleverly-tmle-beta-f1")
import numpy as np
import cleverly
assert "beta-f1" in cleverly.__file__
from cleverly.msm import MSM
from tests.unit import test_longitudinal_policy_msm as t
from tests import discrete_law_longitudinal_multivalue as law
warnings.simplefilter("ignore")
LABELS = t.LABELS
def sat(link):
    return MSM(design=lambda label, horizon, w: np.column_stack([np.full(len(w), float(label == item)) for item in LABELS]),
               terms=LABELS, design_kind="known", link=link)
frame = law.sample(law.PROBS, 900, 7)
for folds in (1, 5):
    sep = t._fit(frame, None, **t._misspecified(n_folds=folds))
    proj = t._fit(frame, sat("logit"), **t._misspecified(n_folds=folds))
    for label in LABELS:
        b = proj.psi(f"msm_regimen[{label}]")
        p = 1/(1+np.exp(-b))
        print(folds, label, p, sep.psi(f"ey_regimen[{label}]"), p - sep.psi(f"ey_regimen[{label}]"))
