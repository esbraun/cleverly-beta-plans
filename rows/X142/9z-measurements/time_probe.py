"""One-step and iterative targeting of a continuous MSM at n = 20,000: wall time and traced peak."""
import sys, time, tracemalloc, warnings, json
sys.path.insert(0, sys.argv[1])
import numpy as np, pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.estimators import TMLE
from cleverly.msm import MSM
warnings.simplefilter("ignore")
n = 20_000
rng = np.random.default_rng(0); w = rng.normal(size=(n, 3)); a = 0.5 * w[:, 0] + rng.normal(size=n)
y = a + w.sum(axis=1) + rng.normal(size=n)
frame = pd.DataFrame({"W0": w[:, 0], "W1": w[:, 1], "W2": w[:, 2], "A": a, "Y": y})
out = {}
for label, opts, mods in [("iterative", {}, ()), ("one_step", {"targeting": "one_step"}, ()), ("one_step, modifier", {"targeting": "one_step"}, ("W1",))]:
    est = TMLE(msm=MSM.linear(doses=(-1.5, 1.5), modifiers=mods), outcome_learner=LinearRegression(),
               treatment_learner=LogisticRegression(max_iter=1000), q_bounds=(-40.0, 40.0), random_state=0, **opts)
    args = dict(outcome="Y", treatment="A", treatment_kind="continuous", covariates=["W0", "W1", "W2"])
    t = time.perf_counter(); r = est.fit(frame, **args).single(); wall = time.perf_counter() - t
    tracemalloc.start(); est.fit(frame, **args); peak = tracemalloc.get_traced_memory()[1]; tracemalloc.stop()
    out[label] = {"wall_s": round(wall, 1), "peak_mb": round(peak / 1e6), "psi_a": r["msm[a]"].psi}
    print(label, out[label], flush=True)
print(json.dumps(out))
