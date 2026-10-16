import time, warnings
import numpy as np
from cleverly.estimators import CTMLE
from cleverly.estimators._oat_stack import fitted_stack, stack_report
from cleverly.learners import ParametricMechanism, ParametricOutcome
from tests.studies import oat_per_arm_laws as laws
warnings.simplefilter("ignore")
def est(k=2, **kw):
    return CTMLE(strategy="oat", oat_design="per_arm",
                outcome_learner=ParametricOutcome("arm_interactions", arm_columns=k - 1),
                treatment_learner=ParametricMechanism(3), g_bounds=laws.G_BOUNDS,
                estimands=kw.pop("estimands", ("ey0", "ey1", "ate")), n_jobs=1, random_state=3, **kw)
for n in (500,1500, 8000):
    frame, _ = laws.BINARY_ACTIVE.sample(n, 11)
    r = est(cross_fit=False).fit(frame, outcome="Y", treatment="A", covariates=["W1","W2","W3"]).single()
    t=time.perf_counter()
    for _ in range(10):
        s = fitted_stack(r); rep = stack_report(s, [0.0,1.0])
    print(n, "stack only", (time.perf_counter()-t)/10)
    t=time.perf_counter()
    for _ in range(5):
        est(cross_fit=True, n_folds=5).fit(frame, outcome="Y", treatment="A", covariates=["W1","W2","W3"])
    print(n, "cf5 fit", (time.perf_counter()-t)/5)
# estimands None
frame, _ = laws.BINARY_ACTIVE.sample(1500, 11)
for e in (None, "all"):
    try:
        r = est(estimands=e).fit(frame, outcome="Y", treatment="A", covariates=["W1","W2","W3"]).single()
        print(e, sorted(r.estimates))
    except Exception as ex:
        print(e, type(ex).__name__, str(ex)[:150])
