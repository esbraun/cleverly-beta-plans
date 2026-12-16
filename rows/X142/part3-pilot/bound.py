import sys, tracemalloc, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from cleverly.estimators import TMLE, _memory
from cleverly.estimators.tmle import TMLE as T
from cleverly.interventions import Shift
from cleverly.data import CausalData
from cleverly.learners import density as dens
n, p, bins = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
rng = np.random.default_rng(0)
W = rng.normal(size=(n, p)); A = W[:, 0] + rng.normal(size=n)
Y = (rng.random(n) < 1 / (1 + np.exp(-(0.3 * A + W[:, 1])))).astype(float)
frame = pd.DataFrame(W, columns=[f"W{j}" for j in range(p)]); frame["A"] = A; frame["Y"] = Y
data = CausalData.from_frame(frame, outcome="Y", treatment="A", covariates=[f"W{j}" for j in range(p)], treatment_kind="continuous")
T._point_memory_scope = lambda self, d: None
seen=[]; orig=_memory.predict
_memory.predict = lambda c: (seen.append(orig(c)), seen[-1])[1]
tables=[]; ol=dens._long_expansion
def wl(*a, **k):
    out=ol(*a, **k); tables.append(out[0].nbytes); return out
dens._long_expansion = wl
kw = {} if bins == 0 else {"density_bins": bins}
eng = TMLE(outcome_learner=LogisticRegression(max_iter=200), treatment_learner=LogisticRegression(max_iter=200),
           policies=[Shift(1.0, cap=float(np.median(A))), Shift(0.0, cap=None)], n_folds=3, random_state=0, simultaneous=False, n_jobs=1, **kw)
tracemalloc.start(); s = tracemalloc.get_traced_memory()[0]
eng.fit(data)
peak = tracemalloc.get_traced_memory()[1] - s
pr = seen[0]; D = 8*n*p
mech = max(tables) if tables else 2*(n*2//3)*(p+1)*8
vec = 8*n*_memory.vector_count(pr.counts)
withmech = _memory.MARGIN*(mech + vec)
print(f"n={n} p={p} bins={bins}: traced {peak/D:.2f} D; guard w/o mechanism {pr.predicted/D:.2f} D; 1.35*(table+vec) {withmech/D:.2f} D; table {mech/D:.2f} D; ratio peak/pred {peak/max(pr.predicted, withmech):.2f}")
