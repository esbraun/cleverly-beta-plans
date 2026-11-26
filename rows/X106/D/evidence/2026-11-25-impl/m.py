import sys, time, resource, numpy as np
from sklearn.linear_model import LogisticRegression
import cleverly.learners.density as d
from cleverly.learners.crossfit import Folds
n, sparse = int(sys.argv[1]), sys.argv[2] == "1"
if not sparse: d._sparse_route = lambda *a: False
rng = np.random.default_rng(4); w = rng.standard_normal((n, 4)); a = 1.5 + 0.6*w[:,0] + rng.standard_normal(n)
t = time.perf_counter()
f, _ = d.fit_conditional_density(LogisticRegression(solver="liblinear", random_state=0), w, a, np.ones(n), Folds(np.arange(n) % 3, 3))
print(n, "sparse" if sparse else "dense", f.n_bins, round(time.perf_counter()-t,1), "s", round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024), "MiB RSS")
