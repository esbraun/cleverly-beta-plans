"""B1-2. Full default refutation call for one hospital target, fixed seed 419."""
import os
import sys
import tempfile
import threading
import time
from pathlib import Path

import psutil

for key in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[key] = "1"
os.environ["MPLBACKEND"] = "Agg"
mode, name = sys.argv[1:]
assert mode in ("pilot", "rows", "wide") and name in ("ate", "rr")
size = 2**30
free = psutil.virtual_memory().available / size
print(mode, name, "available GiB", round(free, 2), flush=True)
if free < {"pilot": 4, "rows": 5, "wide": 12}[mode]:
    sys.exit("Insufficient free RAM for this cell")


def guard():
    while True:
        if psutil.virtual_memory().available < 3.5 * size:
            print("Stopping for shared machine reserve.", flush=True)
            os._exit(77)
        time.sleep(.1)


threading.Thread(target=guard, daemon=True).start()
import cleverly as cl
from cleverly import plotting
from cleverly.sensitivity import covariate_balance
from cleverly.exceptions import CapabilityError
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

n = 5000 if mode == "pilot" else 200000
rng = np.random.default_rng(419)
pr = 1 / np.arange(1, 121)**.85
h = rng.choice(120, n, p=pr / pr.sum())
weak = (h % 13 == 0).astype(int)
a = rng.binomial(1, np.where(weak, .04, .5))
z = rng.normal(size=n)
y = rng.binomial(1, .019 + .012*a + .006*(z > 0)).astype(float)
m = rng.binomial(1, .9 - .1*(z > 0))
y[m == 0] = np.nan
w = 1 + (h % 4)/4
if mode == "wide":
    cols = [f"x.{i}" for i in range(148)]
    f = pd.DataFrame(rng.normal(size=(n,148)), columns=cols, index=rng.permutation(n)+50)
    f = f.assign(z=z, code=pd.Categorical(rng.integers(40, size=n).astype(str)))
    adjust = ("z", "code", *cols)
else:
    f = pd.DataFrame(dict(z=z, weak=weak, high=(z > 0).astype(int)), index=rng.permutation(n)+50)
    adjust = ("z", "weak", "high")
f = f.assign(a=a, y=y, w=w, h=h, m=m)
before = pd.util.hash_pandas_object(f)
q = np.bincount(h, weights=w**2)
print("n, observed, events, hospitals, K0 before arm gate", n, m.sum(), np.nansum(y),
      len(q), q.sum()**2 / (q @ q))
print("weak rows, realized treatment shares weak/other (law .04/.5)",
      weak.sum(), a[weak == 1].mean(), a[weak == 0].mean(), flush=True)
model = LogisticRegression(max_iter=300)
study = cl.CausalStudy(f, design=cl.PointTreatment(outcome="y", treatment="a",
    adjustment=adjust, weights="w", cluster="h", missingness="m"))
target = cl.ATE(reference=0) if name == "ate" else cl.RiskRatio(reference=0)
started = time.monotonic()
r = study.identify(target).estimate(outcome_learner=model, treatment_learner=model,
    missingness_learner=model, random_state=419, cross_fit=False, n_jobs=1)
table = r.to_frame()
print("fitted", name, float(table.psi.iloc[0]), table.support.iloc[0],
      "elapsed", time.monotonic()-started, flush=True)
print("expect 60, at most 180 learner fits", r.diagnostics.planned_refits(estimand=name), flush=True)
ref = time.monotonic()
report = r.diagnostics.refute(estimand=name, random_state=419)
print("elapsed", time.monotonic()-ref, flush=True)
print(report.summary())
print("expected", name, "full cohort, seed 419. Observed", report.estimand,
      report.sample, report.random_state)
assert report.estimand == name and report.sample is None and report.random_state == 419
counts = []
for test in ("placebo", "random_common_cause", "subset"):
    rec = report[test]
    print(test, "draws", len(rec.values), "failures", len(rec.failures),
          "rung", rec.rung, "verdict", rec.verdict, "p", rec.statistic_pvalue,
          "mean", float(np.mean(rec.values)), flush=True)
    counts.append(len(rec.values))
    assert not rec.failures and np.isfinite(rec.values).all()
def matches(draws):
    return draws == [20, 20, 20]
print("expected 3 x 20 and changed count detected", counts, not matches([20, 19, 20]))
assert matches(counts) and not matches([20, 19, 20])
print("source unchanged", before.equals(pd.util.hash_pandas_object(f)))
assert before.equals(pd.util.hash_pandas_object(f))
