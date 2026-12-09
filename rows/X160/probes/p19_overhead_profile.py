"""C6 support: where rank_exposures spends time outside the learners. n = 20,000, 30 numeric
covariates, m binary candidates, LogisticRegression nuisances (binary outcome), cross-fitted
(default folds), keep_fits=False. Prints wall, the time inside sklearn fit/predict calls, the
plan's wall, and the top cumulative functions of a cProfile run.

Usage: python p19_overhead_profile.py [m]   (default 20)
"""
import cProfile
import pstats
import sys
import time
import warnings

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

from cleverly.estimators import TMLE
from cleverly.exposure_ranking import rank_exposures, rank_exposures_plan

warnings.filterwarnings("ignore")
m = int(sys.argv[1]) if len(sys.argv) > 1 else 20
rng = np.random.default_rng(0)
n, p = 20_000, 30
W = rng.normal(size=(n, p))
f = pd.DataFrame(W, columns=[f"w{i}" for i in range(p)])
for j in range(m):
    f[f"x{j}"] = rng.binomial(1, 1 / (1 + np.exp(-0.3 * W[:, j % p])))
f["Y"] = rng.binomial(1, 1 / (1 + np.exp(-(0.3 * W[:, 0] + 0.2 * f.x0))))
cands, covs = [f"x{j}" for j in range(m)], [f"w{i}" for i in range(p)]
est = TMLE(outcome_learner=LogisticRegression(max_iter=500), treatment_learner=LogisticRegression(max_iter=500))

learner = [0.0]
orig_fit, orig_pp = LogisticRegression.fit, LogisticRegression.predict_proba
def fit(self, *a, **k):
    t = time.perf_counter(); r = orig_fit(self, *a, **k); learner[0] += time.perf_counter() - t; return r
def pp(self, *a, **k):
    t = time.perf_counter(); r = orig_pp(self, *a, **k); learner[0] += time.perf_counter() - t; return r
LogisticRegression.fit, LogisticRegression.predict_proba = fit, pp

t = time.perf_counter()
plan = rank_exposures_plan(f, outcome="Y", candidates=cands, covariates=covs, estimator=est)
print(f"plan wall {time.perf_counter() - t:.1f}s; {plan.total_fits} fits")
pr = cProfile.Profile()
t = time.perf_counter(); learner[0] = 0.0
pr.enable()
rank_exposures(f, outcome="Y", candidates=cands, covariates=covs, estimator=est, keep_fits=False)
pr.disable()
wall = time.perf_counter() - t
print(f"m={m}: wall {wall:.1f}s, sklearn fit+predict_proba {learner[0]:.1f}s, rest {wall - learner[0]:.1f}s")
st = pstats.Stats(pr); st.sort_stats("cumulative")
rows = [(v[3], k) for k, v in st.stats.items() if "cleverly" in k[0]]
rows.sort(reverse=True)
for cum, (fn, line, name) in rows[:30]:
    print(f"{cum:7.1f}s  {fn.split('src/')[-1]}:{line} {name}")
st2 = sorted(((v[2], k) for k, v in st.stats.items()), reverse=True)[:12]
print("-- top self time")
for tt, (fn, line, name) in st2:
    print(f"{tt:7.1f}s  {fn.split('site-packages/')[-1].split('src/')[-1]}:{line} {name}")
