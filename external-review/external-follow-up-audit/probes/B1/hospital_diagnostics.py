"""B1 diagnostic continuation. No Monte Carlo or refutation loop."""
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
r = study.identify(target).estimate(outcome_learner=model, treatment_learner=model,
    missingness_learner=model, random_state=419, cross_fit=False, n_jobs=1)
table = r.to_frame()
print("expected experimental, truth", .012 if name == "ate" else .034/.022)
print(table.to_string(index=False))
print(r.summary(), flush=True)
support = r.diagnostics.support()
print("expect observation + joint denominator", support.mechanisms)
print(support.summary(), flush=True)
bal = covariate_balance(r)
print("balance rows expected", n, "got", bal.n, "features", len(bal.rows), bal.band_note)
for label in ("z", "weak") if mode != "wide" else ("z",):
    row = next(x for x in bal.rows if x.covariate == label)
    x = f[label].to_numpy()
    treated = a == 1
    seen = treated & (m == 1)
    expected = np.average(x[treated], weights=w[treated])
    print(label, "before treated expected, actual, omit weights, observed only", expected,
          row.mean_group, x[treated].mean(), np.average(x[seen], weights=w[seen]))
    print("SMD before/after", row.smd_unweighted, row.smd_weighted)
    assert np.isclose(row.mean_group, expected, rtol=0, atol=1e-10)
    assert abs(expected-x[treated].mean()) > 1e-8
    assert abs(expected-np.average(x[seen], weights=w[seen])) > 1e-8
print("max abs weighted SMD", max(abs(x.smd_weighted) for x in bal.rows), flush=True)
fig = plotting.forest(r)
fig.canvas.draw()
print("expect experimental note", plotting.notes(fig), flush=True)
plt.close(fig)
try:
    bench = r.sensitivity.benchmark(covariates=("z",), random_state=419)
except CapabilityError as exc:
    if name != "rr":
        raise
    print("expected RR refusal", exc)
else:
    print("ATE benchmark", bench)
    print(r.sensitivity.omitted_confounding(benchmark=bench).summary(), flush=True)
print("default refit preview only", r.diagnostics.planned_refits(estimand=name), flush=True)
with tempfile.TemporaryDirectory() as td:
    file = Path(td) / "hospital.joblib"
    r.save(file)
    reloaded = cl.load(file)
    print("table, summary, mechanism rows, unchanged frame expected all True",
          table.equals(reloaded.to_frame()), str(r.summary()) == str(reloaded.summary()),
          support.mechanisms == reloaded.diagnostics.support().mechanisms,
          before.equals(pd.util.hash_pandas_object(f)), flush=True)
tilt = r.sensitivity.missingness(gamma=(-1., 0., 1.), estimands=(name,))
print("expect descriptive clustered tilt", tilt.descriptive)
print(tilt.summary())
tf = tilt.to_frame()
print(tf.to_string(index=False))
print("gamma=0 expected fitted point, got", table.psi.iloc[0], tf.loc[tf.is_mar, "psi"].iloc[0], flush=True)
