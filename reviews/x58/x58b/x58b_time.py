# Run from the cleverly-tmle clone: .venv/bin/python -I -c "import sys; sys.path[:0]=['.','src']; exec(open('../cleverly-beta-plans/reviews/x58/x58b/<script>').read())"
import time, warnings
import numpy as np
from cleverly.estimators import CTMLE
from cleverly.learners import ParametricMechanism, ParametricOutcome
from tests.studies import oat_per_arm_laws as laws
warnings.simplefilter("ignore")

def fit(frame, k=2, weights=None, **kw):
    est = CTMLE(strategy="oat", oat_design="per_arm",
                outcome_learner=ParametricOutcome("arm_interactions", arm_columns=k - 1),
                treatment_learner=ParametricMechanism(3), g_bounds=laws.G_BOUNDS,
                estimands=kw.pop("estimands", ("ey0", "ey1", "ate")), simultaneous=False, n_jobs=1, random_state=3, **kw)
    extra = {} if weights is None else {"weights": weights}
    return est.fit(frame, outcome="Y", treatment="A", covariates=["W1", "W2", "W3"], **extra).single()

for n in (1500, 4000):
    frame, _ = laws.BINARY_ACTIVE.sample(n, 11)
    for label, kw in (("in-sample", dict(cross_fit=False)), ("cf5", dict(cross_fit=True, n_folds=5)), ("cf5 r3", dict(cross_fit=True, n_folds=5, repeats=3))):
        fit(frame, **kw)
        t = time.perf_counter(); reps = 10
        for _ in range(reps):
            r = fit(frame, **kw)
        print(n, label, f"{(time.perf_counter() - t) / reps:.3f} s", r["ate"].inference)
frame, _ = laws.THREE_ARM_ACTIVE.sample(1500, 11)
t = time.perf_counter()
for _ in range(10):
    r = fit(frame, k=3, cross_fit=False, estimands=("ey", "ate"))
print("three-arm in-sample", f"{(time.perf_counter() - t) / 10:.3f} s", sorted(r.estimates))
frame, _ = laws.BINARY_WEIGHTED.sample(1500, 11)
t = time.perf_counter()
for _ in range(10):
    r = fit(frame, cross_fit=False, weights="wt")
print("weighted in-sample", f"{(time.perf_counter() - t) / 10:.3f} s", r["ate"].inference)
