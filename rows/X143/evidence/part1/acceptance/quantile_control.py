"""X143 acceptance: one _LinearQuantile fit vs QuantileRegressor(highs), 8000 x 20 (SH shape)."""
import json, sys, time
import numpy as np
from sklearn.linear_model import QuantileRegressor
from cleverly.sensitivity.marginal import _LinearQuantile

rng = np.random.default_rng(int(sys.argv[1]) if len(sys.argv) > 1 else 0)
n, p = 8000, 20
X = rng.normal(size=(n, p))
y = X @ rng.normal(size=p) + rng.standard_t(4, size=n)
w = rng.uniform(0.2, 3.0, size=n)
for rep in range(3):
    for tau in (0.1, 0.5, 0.9):
        for name, make in (("baseline", lambda: QuantileRegressor(quantile=tau, alpha=0.0, solver="highs")),
                           ("candidate", lambda: _LinearQuantile(quantile=tau))):
            model = make()
            t = time.perf_counter(); model.fit(X, y, sample_weight=w); wall = time.perf_counter() - t
            print(json.dumps({"rep": rep, "tau": tau, "arm": name, "wall": round(wall, 4),
                              "solver": getattr(model, "solver_", "primal")}), flush=True)
