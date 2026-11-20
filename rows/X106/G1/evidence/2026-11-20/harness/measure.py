"""One refute() call in this process, for X106 G1 acceptance. Prints one JSON line.

Usage: python measure.py CELL  (cleverly is imported from PYTHONPATH; threads pinned to 1)
"""
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[k] = "1"
import json, sys, threading, time, warnings
warnings.simplefilter("ignore")

def rss():
    with open("/proc/self/status") as f:
        for line in f:
            if line.startswith("VmRSS:"):
                return int(line.split()[1]) * 1024
    return 0

def hwm():
    with open("/proc/self/status") as f:
        for line in f:
            if line.startswith("VmHWM:"):
                return int(line.split()[1]) * 1024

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

CELL = sys.argv[1]
SPEC = {
    "M1": ("point", 1_000_000, ("subset",), 20),
    "M2": ("point", 1_000_000, ("subset",), 100),
    "M3": ("banded", 300_000, ("placebo",), 100),
    "M4": ("survival", 5_000, ("subset",), 20),  # amended: a Cox fit at 20k takes ~9 min
    "M5": ("panel", 100_000, ("placebo",), 20),
    "T1": ("structural", 100_000, ("subset",), 20),
    "T2": ("banded", 100_000, ("placebo",), 20),
    "N1": ("point", 10_000, ("subset", "placebo"), 20),
}
kind, n, tests, R = SPEC[CELL]
out = {"cell": CELL, "n": n, "R": R, "tests": tests}
t0 = time.perf_counter()
import numpy as np, pandas as pd
import cleverly
from cleverly.validation import refute
out["cleverly"] = cleverly.__file__
out["t_import"] = time.perf_counter() - t0

t = time.perf_counter()
sys.path.insert(0, os.environ.get("G1_TESTS_REPO", "/home/user/cleverly-tmle"))
if kind == "point":
    from sklearn.linear_model import LinearRegression, LogisticRegression
    from cleverly.estimators import TMLE
    rng = np.random.default_rng(20261120)
    w = rng.normal(size=(n, 3))
    a = rng.binomial(1, 1 / (1 + np.exp(-w[:, 0])))
    y = rng.binomial(1, 1 / (1 + np.exp(-(0.5 * w[:, 0] - 0.3 * w[:, 1] + 0.5 * a))))
    frame = pd.DataFrame({"W1": w[:, 0], "W2": w[:, 1], "W3": w[:, 2], "A": a, "Y": y.astype(float)})
    est = TMLE(outcome_learner=LogisticRegression(max_iter=200), treatment_learner=LogisticRegression(max_iter=200),
               cross_fit=True, n_folds=2, simultaneous=False, random_state=0)
    fit = lambda: est.fit(frame, outcome="Y", treatment="A", covariates=["W1", "W2", "W3"]).single()
    estimand = "ate"
elif kind == "banded":
    from cleverly.estimators import TMLE
    from cleverly.interventions import Support
    from tests import dose_declarations as law
    from tests.unit.test_mtp_declared_support import INSIDE, NATURAL
    frame = law.point_frame(n=n)
    est = TMLE(policies=[NATURAL, INSIDE], ratio="classifier", **law.point_learners())
    fit = lambda: est.fit(frame, outcome="Y", treatment="A", covariates=["W"],
                          treatment_support=Support(0.0, law.upper)).single()
    estimand = "ate_policy[inside vs natural course]"
elif kind == "panel":
    from cleverly.interventions import Support
    from cleverly.longitudinal import LTMLE, DynamicRegimen
    from tests import dose_declarations as law
    from tests.unit.test_mtp_declared_support import INSIDE, NATURAL
    frame = law.panel_frame(n=n)
    regimens = {"natural": NATURAL, "up at 2": DynamicRegimen("up at 2", (NATURAL, INSIDE))}
    est = LTMLE(regimens, reference="natural", **law.panel_learners())
    fit = lambda: est.fit(frame, continuous_treatment={"A1": Support(0.0, law.upper), "A2": Support(0.0, law.upper)}, **law.PANEL)
    estimand = "ate_regimen[up at 2 vs natural]"
elif kind == "structural":
    from cleverly.datasets import make_longitudinal
    from cleverly.learners import GLM
    from cleverly.longitudinal import StructuralNestedMean
    frame, _ = make_longitudinal(n=n, seed=0, censoring=False)
    est = StructuralNestedMean({"always": 1, "never": 0}, outcome_learner=GLM(family="binomial"),
                               treatment_learner=GLM(family="binomial"), n_folds=2, random_state=0, simultaneous=False)
    fit = lambda: est.fit(frame, outcome="Y", treatment=["A1", "A2"], baseline=["W1", "W2"], time_varying=[[], ["L2"]])
    estimand = "blip[A1:1.0:intercept]"
elif kind == "survival":
    from tests.unit.test_continuous_survival_refute import _estimator, _frame
    frame = _frame(n=n)
    est = _estimator()
    fit = lambda: est.fit(frame, time="time", event="event", treatment="A", baseline=["W"])
    estimand = "ate_regimen[1 vs 0, 1 @ t=2]"
out["t_fixture"] = time.perf_counter() - t

t = time.perf_counter(); result = fit(); out["t_fit"] = time.perf_counter() - t
del frame
import gc; gc.collect()
t = time.perf_counter()
with Poll() as p:
    report = refute(result, estimand=estimand, tests=tests, n_replicates=R, random_state=7)
out["t_refute"] = time.perf_counter() - t
out["rss_refute_start"] = p.start
out["rss_refute_peak"] = p.peak
out["rss_refute_incr"] = p.peak - p.start
out["hwm"] = hwm()
import hashlib, struct
h = hashlib.sha256()
for test in report.tests:
    h.update(test.name.encode())
    for v in test.values:
        h.update(struct.pack("<d", v))
out["values_sha"] = h.hexdigest()
print(json.dumps(out), flush=True)
