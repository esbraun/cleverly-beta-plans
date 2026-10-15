import warnings
import numpy as np
from cleverly.estimators import CTMLE
from cleverly.learners import ParametricMechanism, ParametricOutcome
from tests.studies import oat_per_arm_laws as laws
warnings.simplefilter("ignore")
frame, _ = laws.BINARY_ACTIVE.sample(1500, 11)
for k in (1, 2):
    e = CTMLE(strategy="oat", oat_design="per_arm",
                outcome_learner=ParametricOutcome("arm_interactions", arm_columns=k),
                treatment_learner=ParametricMechanism(3), g_bounds=laws.G_BOUNDS, n_jobs=1, random_state=3,
                simultaneous=False, cross_fit=False, estimands=("ey0","ey1","ate"))
    r = e.fit(frame, outcome="Y", treatment="A", covariates=["W1","W2","W3"]).single()
    print(k, {n:(round(v.psi,4), v.inference, round(v.std_error,5) if v.inference=="influence_curve" else None) for n,v in r.estimates.items()})
