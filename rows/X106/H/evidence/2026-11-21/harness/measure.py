"""One refute() call in this process, for X106 H acceptance (comparison plan section 7).

Usage: python measure.py CELL ARM
  P1 base: refute(fit) on 300k rows, default battery;  P1 cand: refute(fit, sample_limit=20_000)
  P2 base: refute(baseline) where baseline is the sampled baseline refitted beforehand (the same
           inner work); P2 cand: refute(fit, sample_limit=20_000)
  M1 base: refute(fit, tests=("subset",), n_replicates=2) on 1m rows (the 2-refit probe);
     M1 cand: refute(fit, sample_limit=20_000), default battery
Fixture: the assessment's refutation family (logistic learners, five folds, two covariates).
Threads pinned to 1. Prints one JSON line with stage times and RSS.
"""
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[k] = "1"
import hashlib, json, struct, sys, threading, time, warnings
warnings.simplefilter("ignore")


def rss():
    with open("/proc/self/status") as f:
        for line in f:
            if line.startswith("VmRSS:"):
                return int(line.split()[1]) * 1024
    return 0


class Poll:
    def __init__(self):
        self.peak = 0; self.stop = False
        self.t = threading.Thread(target=self.run, daemon=True)
    def run(self):
        while not self.stop:
            self.peak = max(self.peak, rss()); time.sleep(0.02)
    def __enter__(self):
        self.start = rss(); self.peak = self.start; self.t.start(); return self
    def __exit__(self, *a):
        self.stop = True; self.t.join(); self.peak = max(self.peak, rss())


CELL, ARM = sys.argv[1], sys.argv[2]
N = int(os.environ.get("H_N") or 0) or {"P1": 300_000, "P2": 300_000, "M1": 1_000_000}[CELL]
LIMIT = 20_000
SEED = 7
out = {"cell": CELL, "arm": ARM, "n": N}
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
import cleverly
from cleverly.estimators import TMLE
from cleverly.validation import refute
out["cleverly"] = cleverly.__file__
rng = np.random.default_rng(20261121)
w = rng.normal(size=(N, 2))
a = rng.binomial(1, 1 / (1 + np.exp(-w[:, 0])))
y = rng.binomial(1, 1 / (1 + np.exp(-(0.5 * w[:, 0] - 0.3 * w[:, 1] + 0.5 * a))))
frame = pd.DataFrame({"W1": w[:, 0], "W2": w[:, 1], "A": a, "Y": y.astype(float)})
est = TMLE(outcome_learner=LogisticRegression(max_iter=200), treatment_learner=LogisticRegression(max_iter=200),
           cross_fit=True, n_folds=5, simultaneous=False, random_state=0)
t = time.perf_counter()
result = est.fit(frame, outcome="Y", treatment="A", covariates=["W1", "W2"]).single()
out["t_fit"] = time.perf_counter() - t
del frame
import gc; gc.collect()
target = result
kwargs = {"random_state": SEED}
if CELL == "M1" and ARM == "base":
    kwargs.update(tests=("subset",), n_replicates=2)
elif ARM == "cand":
    kwargs.update(sample_limit=LIMIT)
elif CELL == "P2":
    # The identical inner work: the sampled baseline, refitted here as refute() refits it.
    from cleverly.validation import refute as module_refute
    import importlib
    module = importlib.import_module("cleverly.validation.refute")
    from cleverly.validation._sampled_refute import draw_rows
    seed = module.resolve_assessment_seed(result, SEED) if hasattr(module, "resolve_assessment_seed") else SEED
    child = module._generated_child_seeds(seed, "sample", 1)[0]
    rows = draw_rows(result.data, child, LIMIT)
    t = time.perf_counter()
    target = module._sampled_baseline(result, module._sampled_data(result, rows), seed)
    out["t_baseline_prefit"] = time.perf_counter() - t
gc.collect()
t = time.perf_counter()
with Poll() as p:
    report = refute(target, **kwargs)
out["t_refute"] = time.perf_counter() - t
out["rss_refute_start"] = p.start
out["rss_refute_peak"] = p.peak
out["rss_refute_incr"] = p.peak - p.start
h = hashlib.sha256()
for test in report.tests:
    for value in test.values:
        h.update(struct.pack("<d", float(value)))
out["values_sha"] = h.hexdigest()[:16]
out["sampled"] = report.sample is not None and report.sample.applied
print(json.dumps(out))
