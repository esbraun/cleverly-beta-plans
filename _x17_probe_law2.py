import warnings
import numpy as np
warnings.simplefilter("ignore")
from sklearn.linear_model import LogisticRegression
from cleverly.estimators import CTMLE
from tests import discrete_law_oat as law
frame = law.frame()
def fit(design, shift=0.0):
    return CTMLE(strategy="oat", oat_design=design, outcome_learner=law.OracleOutcome(shift=shift),
        treatment_learner=LogisticRegression(C=np.inf, max_iter=1000), cross_fit=False, simultaneous=False,
        estimands=("ey", "ate"), random_state=0).fit(frame, outcome="Y", treatment="A").single()
for sh in (0.0, 0.05, -0.1):
    p, s = fit("per_arm", sh), fit("shared", sh)
    print(sh, {k: (p.estimates[k].psi, p.estimates[k].psi - s.estimates[k].psi) for k in p.estimates})
