"""X142 Part I witness 6: a point density fit at 1M x 100, 40 core bins, with PooledHazardLogistic."""
import json, resource, sys, time
import numpy as np
from cleverly.learners import Folds, PooledHazardLogistic, fit_conditional_density
from cleverly.learners import density as dm
n, p, k = 1_000_000, 100, 40
rng = np.random.default_rng(0)
w = rng.normal(size=(n, p))
a = w[:, :5].sum(axis=1) * 0.3 + rng.normal(size=n)
base = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
folds = Folds.single(n)
mech, reading, kept = dm.density_fit_memory(PooledHazardLogistic(), a, [folds], p, n_bins=k)
grid = dm._grid(a, None, k, None, None)
records, columns, _ = dm._table_size(__import__("sklearn.linear_model", fromlist=["x"]).LogisticRegression(), p, grid, None)
t = time.time()
density, report = fit_conditional_density(PooledHazardLogistic(), w, a, np.ones(n), folds, n_bins=k)
wall = time.time() - t
peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
out = {"n": n, "p": p, "core_bins": k, "bins": grid.n_total, "wall_s": round(wall, 1),
       "peak_rss_bytes": peak * 1024, "rss_before_fit_bytes": base * 1024,
       "guard_mechanism": mech, "guard_reading": reading, "guard_kept": kept,
       "table_bytes_table_route": records * columns * 8,
       "integrated": report.integrated, "min_density": report.min_density}
print(json.dumps(out, indent=1))
