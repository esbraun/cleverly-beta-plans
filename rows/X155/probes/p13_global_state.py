"""X155 p13: C7 global state around a direct point riesz_tmle fit, its summary and plot, and the
result surface against a TMLE result.
  $PY rows/X155/probes/p13_global_state.py
"""
import warnings

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

from cleverly import ATE, CausalStudy, PointTreatment

rng = np.random.default_rng(0)
n = 500
w1, w2 = rng.uniform(-1, 1, n), rng.uniform(-1, 1, n)
a = rng.binomial(1, 1 / (1 + np.exp(-w1)))
y = rng.binomial(1, 1 / (1 + np.exp(-(a + w2))))
f = pd.DataFrame({"Y": y, "A": a, "W1": w1, "W2": w2})
eff = CausalStudy(f, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2"))).identify(ATE())
np.random.seed(123)
state = np.random.get_state()[1].copy()
filters = list(warnings.filters)
rc = dict(matplotlib.rcParams)
figs = len(plt.get_fignums())
res = eff.estimate("riesz_tmle", outcome_learner=LogisticRegression(), random_state=0)
str(res.summary()); res.to_frame(); res.plot()
print("global RNG unchanged", np.array_equal(state, np.random.get_state()[1]))
print("warning filters unchanged", filters == list(warnings.filters))
print("rcParams changed keys", [k for k in rc if rc[k] != matplotlib.rcParams[k]][:5])
print("open figures added", len(plt.get_fignums()) - figs)
tm = eff.estimate("tmle", outcome_learner=LogisticRegression(), treatment_learner=LogisticRegression(), random_state=0)
pub = lambda o: {m for m in dir(o) if not m.startswith("_")}  # noqa: E731
print("on TMLE result, not on Riesz:", sorted(pub(tm) - pub(res))[:30])
print("on Riesz, not on TMLE:", sorted(pub(res) - pub(tm))[:30])
print("to_frame columns equal", list(tm.to_frame().columns) == list(res.to_frame().columns))
print("diagnostics ops", [c.operation for c in res.diagnostics.capabilities if not c.available][:20])
