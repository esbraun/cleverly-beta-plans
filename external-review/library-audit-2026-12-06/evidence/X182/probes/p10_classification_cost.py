"""X182 probe 10 (C6): cost of the support classification and label work at 100k x 100.
The classification reads the estimator and data before any learner; time it apart from the fit
with cProfile, using a near-free L0 learner on five columns (logistic/linear) so the fit is short.
Run: PYTHONPATH=. .venv/bin/python <this file>
"""
from __future__ import annotations
import cProfile, pstats, time, warnings, io
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import make_pipeline
import cleverly as cl

warnings.simplefilter("ignore")
n, p = 100_000, 100
rng = np.random.default_rng(0)
X = rng.normal(size=(n, p))
A = rng.binomial(1, 1 / (1 + np.exp(-0.5 * X[:, 0])))
Y = rng.binomial(1, 1 / (1 + np.exp(-(0.3 * A + 0.5 * X[:, 1]))))
cols = [f"x{i}" for i in range(p)]
f = pd.DataFrame(X, columns=cols); f["A"] = A; f["Y"] = Y
L0 = lambda: make_pipeline(ColumnTransformer([("k", "passthrough", list(range(5)))]), LogisticRegression(max_iter=200))
eff = cl.CausalStudy(f, design=cl.PointTreatment(outcome="Y", treatment="A", adjustment=tuple(cols))).identify(cl.ATE(reference=0))
pr = cProfile.Profile()
t0 = time.time(); pr.enable()
r = eff.estimate(outcome_learner=L0(), treatment_learner=L0(), cross_fit=False, random_state=1)
pr.disable(); wall = time.time() - t0
st = pstats.Stats(pr); st.sort_stats("cumulative")
tot = {}
for (fn, line, name), (cc, nc, tt, ct, callers) in st.stats.items():
    if "_support" in fn or "_inference_status" in fn or "_declarations" in fn:
        tot[(fn.split("cleverly/")[-1], name)] = ct
top = sorted(tot.items(), key=lambda kv: -kv[1])[:8]
print(f"fit wall {wall:.1f}s; label {r['ate'].support.label} row {r['ate'].support.row}")
for k, v in top:
    print(f"  {v:7.2f}s cumulative  {k}")
