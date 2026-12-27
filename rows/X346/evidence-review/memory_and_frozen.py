"""Traced peak of one fit at a larger size, and the time a snapshot of a large frozen learner takes."""
import copy, sys, time, tracemalloc, warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LogisticRegression, Ridge
from cleverly.estimators import TMLE
rng = np.random.default_rng(0); n, p = 100_000, 20
X = rng.normal(size=(n, p)); d = pd.DataFrame(X, columns=[f"W{j}" for j in range(p)]); d["A"] = rng.integers(0, 2, n); d["Y"] = X[:, 0] + d.A + rng.normal(size=n)
for cf in (False, True):
    e = TMLE(estimands=("ate",), outcome_learner=Ridge(), treatment_learner=LogisticRegression(), cross_fit=cf, q_bounds=(-40.0, 40.0), random_state=0)
    kw = dict(outcome="Y", treatment="A", covariates=[f"W{j}" for j in range(p)])
    e.fit(d.head(500), **kw); tracemalloc.start(); r = e.fit(d, **kw).single(); peak = tracemalloc.get_traced_memory()[1]; tracemalloc.stop()
    times = []
    for _ in range(3): t = time.perf_counter(); e.fit(d, **kw); times.append(time.perf_counter() - t)
    print(f"n={n} p={p} cross_fit={cf} traced peak {peak / 1e6:.1f} MB, fit {min(times):.3f} s, estimate {float(r.estimates['ate'].psi).hex()}")
m = RandomForestRegressor(200, random_state=0).fit(X[:5000], d.Y[:5000]); t = time.perf_counter(); copy.deepcopy(m); print(f"deep copy of a 200-tree forest fitted on 5,000 rows: {time.perf_counter() - t:.3f} s; one prediction on 5,000 rows", end=" ")
t = time.perf_counter(); m.predict(X[:5000]); print(f"{time.perf_counter() - t:.3f} s")
