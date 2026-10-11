"""X8: is the v2_a_arm__outcome_correct smoke bias noise, finite-sample bias, or a defect?

Fits the declared outcome_correct configuration (correct Q, intercept-only g, logit MSM (1, a),
strata) on independent seeds (not the declared stream) at n = 2,000 and n = 8,000.
"""
import sys
import time
import warnings

import numpy as np
import pandas as pd
from sklearn.dummy import DummyClassifier

warnings.simplefilter("ignore")
from tests.studies import stratified_alternating_law as law
from tests.studies import stratified_incremental_msm_properties as props

n, reps, configuration = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
outcome_right = configuration in {"both_correct", "outcome_correct"}
treatment_right = configuration in {"both_correct", "treatment_correct"}
rows = []
start = time.time()
for r in range(reps):
    frame = law.sample(n, 9_000_000 + 10_000 * n // 1000 + r)
    result = props.fit_msm(
        frame,
        msm=props.ARM_MSM,
        outcome_learner=props.logistic() if outcome_right else DummyClassifier(strategy="prior"),
        treatment_learner=props.logistic() if treatment_right else DummyClassifier(strategy="prior"),
    )
    for s in law.STRATA:
        name = f"msm[a][V={s}]"
        rows.append(dict(s=s, est=result[name].psi, se=result[name].std_error,
                         truth=law.TRUTH_ARM_MSM[name]))
d = pd.DataFrame(rows)
print(configuration, "n", n, "reps", reps, "seconds", round(time.time() - start, 1))
for s, x in d.groupby("s"):
    err = x.est - x.truth
    sd = x.est.std()
    b = err.mean() / sd
    half = 2.576 / np.sqrt(len(x))
    print(f"V={s} bias {err.mean():+.4f} sd {sd:.4f} bias/sd {b:+.3f} "
          f"99% CI [{b - half:+.3f}, {b + half:+.3f}] se/sd {x.se.mean() / sd:.3f}")
