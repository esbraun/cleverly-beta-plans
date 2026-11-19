import sys, tracemalloc, functools, numpy as np, pandas as pd
from scipy.special import expit
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.learners import GLM
from cleverly.estimators import DRTMLE
import cleverly.estimators.targeting as T, cleverly.estimators.drtmle as D, cleverly.estimators._nuisance as N
n=int(sys.argv[1]); K=int(sys.argv[2])
log=[]; depth=[0]
def wrap(mod, name):
    f=getattr(mod,name)
    @functools.wraps(f)
    def g(*a, **k):
        if depth[0]: return f(*a, **k)
        depth[0]+=1; cur0=tracemalloc.get_traced_memory()[0]; tracemalloc.reset_peak()
        try: return f(*a, **k)
        finally:
            cur1, pk = tracemalloc.get_traced_memory(); depth[0]-=1
            log.append((name, cur0/2**20, pk/2**20, cur1/2**20))
    setattr(mod,name,g)
wrap(N,"fit_inner_designs"); wrap(D,"fit_reduced"); wrap(T,"solve_submodel"); wrap(T,"_solve_reduced_mechanism"); wrap(T,"build_submodel"); wrap(T, "_close_at_frozen_reductions")
D.fit_inner_designs = N.fit_inner_designs
rng = np.random.default_rng(20261114)
w = rng.normal(size=(n, 4)); t = rng.binomial(1, expit(.2*w[:, 0]-.2*w[:, 1]))
y = rng.binomial(1, expit(-.4+.5*t+.3*w[:, 0]-.2*w[:, 1]))
frame = pd.DataFrame(w, columns=["W1", "W2", "W3", "W4"]); frame["A"] = t; frame["Y"] = y
eng = DRTMLE(estimands=("ate",), outcome_learner=GLM(family="binomial"), treatment_learner=LogisticRegression(max_iter=1000), n_folds=K, random_state=20261114, reduced_outcome_learner=LinearRegression(), reduced_treatment_learner=LogisticRegression(max_iter=1000), reduced_mechanism_residual_learner=LinearRegression())
tracemalloc.start(); b=tracemalloc.get_traced_memory()[0]/2**20
res = eng.fit(frame, outcome="Y", treatment="A", covariates=["W1", "W2", "W3", "W4"])
cur,pk=tracemalloc.get_traced_memory()
for name,c0,p,c1 in log: print(f"{name:28s} entry {c0-b:7.1f} peak {p-b:7.1f} exit {c1-b:7.1f}")
print("end", cur/2**20-b)
import hashlib
r = res.single() if hasattr(res,'single') else res
e = r.estimates["ate"]
h = hashlib.sha256()
for a in (np.atleast_1d(e.psi), np.atleast_1d(getattr(e,'variance',np.nan)), np.asarray(e.influence_curve)): h.update(np.ascontiguousarray(a, dtype=float).tobytes())
print("digest", h.hexdigest()[:16], float(e.psi))
