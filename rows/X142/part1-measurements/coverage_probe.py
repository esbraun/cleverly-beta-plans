"""X142 part 1 cell C-D: the density coverage test's own work at n x p (uniform PITs, the default
spline basis, the default null draws). Fresh process; peak RSS above the inputs."""
import sys, time, resource, json
import numpy as np
from cleverly.validation import _density_checks as dc
n, p = int(sys.argv[1]), int(sys.argv[2])
rng = np.random.default_rng(7)
x = rng.standard_normal((n, p)); u = rng.uniform(size=n)
rss = lambda: resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024
base = rss(); t0 = time.time()
t = dc.coverage_test(u, x, [False] * p, np.random.default_rng(1))
import cleverly
print(json.dumps({"n": n, "p": p, "call": "coverage", "seconds": time.time() - t0, "peak_mb": rss(),
                  "above_fit_mb": rss() - base, "x_mb": n * p * 8 / 2**20, "columns": t.columns,
                  "draws": dc.COVERAGE_NULL_DRAWS, "statistic": t.statistic, "pvalue": t.pvalue,
                  "local": t.local, "cleverly": cleverly.__file__}), flush=True)
