"""X166 p14: the longitudinal MTP memory guard's prediction against the measured traced peak.

LTMLE with the continuous-law Shift plans (tests/studies/longitudinal_mtp_common.py) on the density
route at the default bins, GLM-type learners (the guard counts the arrays held with GLM, logistic
and linear learners), K noise baseline columns. Usage, from the cleverly-tmle checkout:
python <this file> N K [n_folds]
"""
import importlib
import sys
import time
import tracemalloc
import warnings

import numpy as np
import pandas as pd

sys.path.insert(0, ".")
warnings.simplefilter("ignore")
from sklearn.linear_model import LinearRegression, LogisticRegression  # noqa: E402
from tests.studies import longitudinal_mtp_common as common  # noqa: E402

from cleverly.learners import GLM  # noqa: E402
from cleverly.longitudinal import LTMLE  # noqa: E402

guard = importlib.import_module("cleverly.longitudinal._memory_guard")
n, k = int(sys.argv[1]), int(sys.argv[2])
folds = int(sys.argv[3]) if len(sys.argv) > 3 else 1
treat = sys.argv[4] if len(sys.argv) > 4 else "logistic"
frame = common.sample_continuous(n, 0)
rng = np.random.default_rng(1)
noise = pd.DataFrame(rng.normal(size=(n, k)), columns=[f"X{j}" for j in range(k)])
frame = pd.concat([frame, noise], axis=1)
captured = []
original = guard.check_fit


def spy(*args, **kwargs):
    out = original(*args, **kwargs)
    captured.append(out)
    return out


guard.check_fit = spy
estimator = LTMLE(
    common.continuous_regimens(), reference="natural",
    outcome_learner=GLM(), pseudo_learner=LinearRegression(), treatment_learner=GLM() if treat == "glm" else LogisticRegression(max_iter=200),
    n_folds=folds, ratio="density", random_state=0, simultaneous=False,
)
tracemalloc.start()
t = time.time()
estimator.fit(frame, outcome="Y", treatment=["A1", "A2"], baseline=["W", *noise.columns],
              time_varying=[[], ["L2"]], continuous_treatment=["A1", "A2"])
_, peak = tracemalloc.get_traced_memory()
p = captured[0] if captured else None
print(f"n={n} k={k} folds={folds} treatment={treat} wall={time.time() - t:.0f}s")
if p is not None:
    c = p.counts
    print(f"counts: n={c.n} p={getattr(c, 'p', '?')} bins={getattr(c, 'bins', '?')} plans={getattr(c, 'plans', '?')}")
    print("outside calibrated range:", guard.outside_range(c), "| family:", c.family)
    print(f"predicted={p.predicted / 1e9:.2f} GB (draw {p.draw / 1e9:.2f}, learner {p.learner / 1e9:.2f})")
print(f"traced peak={peak / 1e9:.2f} GB; ratio predicted/peak={(p.predicted / peak) if p else float('nan'):.2f}")
