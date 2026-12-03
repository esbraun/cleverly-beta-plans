"""X139 K5 follow-up (impl review A3 finding 6), run from a cleverly-tmle checkout.

1. The nuisance stage at n 10,000, p 50 with the treatment selection replaced by a constant
   propensity (Cox jobs only), n_jobs 1 vs 4, three alternating runs each.
2. The whole fit at the same size with n_jobs 1 and 4: estimates, standard errors and
   influence curves compared bitwise.
"""

from __future__ import annotations

import json
import sys
import time

import numpy as np

sys.path.insert(0, sys.argv[1])  # the perf folder, for its data law
import perf  # noqa: E402

from cleverly.survival import ContinuousSurvivalTMLE, engine  # noqa: E402
from cleverly.survival.data import ContinuousSurvivalData  # noqa: E402

frame = perf._survival_data(10_000, 50)
names = [f"w{k}" for k in range(50)]
data = ContinuousSurvivalData(
    frame["t"].to_numpy(), frame["d"].to_numpy(), frame["a"].to_numpy(),
    frame[names].to_numpy(), ("t", "d", "a", *names), None, "pandas",
)


class Stop(Exception):
    pass


def nuisance(jobs: int) -> float:
    hazards, propensity = engine.InitialHazards, engine._fit_propensity
    marks = {}
    start = time.perf_counter()

    def stop(*args, **kwargs):
        marks["t"] = time.perf_counter() - start
        raise Stop

    def constant(learner, L, A, train, predict, folds, seed):
        return np.full(int(np.sum(predict)), float(np.mean(A[train]))), None

    engine.InitialHazards, engine._fit_propensity = stop, constant
    try:
        ContinuousSurvivalTMLE([1.0, 2.0], random_state=1, n_jobs=jobs).fit_data(data)
    except Stop:
        pass
    finally:
        engine.InitialHazards, engine._fit_propensity = hazards, propensity
    return marks["t"]


out = {"cox_only": []}
for r in range(3):
    one, four = nuisance(1), nuisance(4)
    out["cox_only"].append({"j1": one, "j4": four, "ratio": one / four})
    print(out["cox_only"][-1], flush=True)

fits = {j: ContinuousSurvivalTMLE([1.0, 2.0], random_state=1, n_jobs=j).fit_data(data) for j in (1, 4)}
a, b = fits[1].to_frame(), fits[4].to_frame()
same = {"frame": bool(a.equals(b)), "columns": list(map(str, a.columns))}
out["whole_fit_bitwise"] = same
print(json.dumps(out, indent=1))
