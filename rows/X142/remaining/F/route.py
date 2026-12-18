"""X142 part F route replay: classifier_ratio with the package default SuperLearner whose base is a
main-terms logistic regression (as tests/unit/test_ratio_dose_candidates.py does), so the ratio
library is that base plus the two DoseSecondOrder candidates. Prints a hash of the ratios and the
tracemalloc peak in units of the history design.  Usage: route.py n p"""
import hashlib, json, sys, time, tracemalloc
import numpy as np
from sklearn.linear_model import LogisticRegression
from cleverly.learners import SuperLearner
from cleverly.learners import library as library_module
from cleverly.learners.crossfit import make_folds
from cleverly.learners.density_ratio import classifier_ratio
library_module.default_library = lambda task, random_state=None: [("logistic", LogisticRegression(max_iter=1000))]
n, p = int(sys.argv[1]), int(sys.argv[2])
rng = np.random.default_rng(3)
h = rng.uniform(-1.0, 1.0, (n, p))
a = 0.5 + rng.normal(size=n) / np.sqrt(1.0 + 0.9 * h[:, 0])
folds = make_folds(n, 2, random_state=0)
sl = SuperLearner(task="classification", n_folds=2, clip=(0.0, 1.0), random_state=0)
tracemalloc.start(); t = time.perf_counter()
(ratio,) = classifier_ratio(sl, h, a, ((1.0, 1.3 * a),), np.ones(n), folds, evaluate_at=[a], dose_columns=(0,))
wall = time.perf_counter() - t
print(json.dumps({"n": n, "p": p, "wall": round(wall, 2), "peak_designs": round(tracemalloc.get_traced_memory()[1] / h.nbytes, 2),
                  "sha": hashlib.sha256(np.asarray(ratio).tobytes()).hexdigest()[:16]}))
