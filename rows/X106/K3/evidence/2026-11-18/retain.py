import gc, sys, numpy as np, pandas as pd, tracemalloc
from scipy.special import expit
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.learners import GLM
from cleverly.estimators import DRTMLE
n=int(sys.argv[1]); K=int(sys.argv[2])
rng = np.random.default_rng(20261114)
w = rng.normal(size=(n, 4)); t = rng.binomial(1, expit(.2*w[:, 0]-.2*w[:, 1]))
y = rng.binomial(1, expit(-.4+.5*t+.3*w[:, 0]-.2*w[:, 1]))
frame = pd.DataFrame(w, columns=["W1", "W2", "W3", "W4"]); frame["A"] = t; frame["Y"] = y
eng = DRTMLE(estimands=("ate",), outcome_learner=GLM(family="binomial"), treatment_learner=LogisticRegression(max_iter=1000), n_folds=K, random_state=20261114, reduced_outcome_learner=LinearRegression(), reduced_treatment_learner=LogisticRegression(max_iter=1000), reduced_mechanism_residual_learner=LinearRegression())
tracemalloc.start()
gc.collect(); base=tracemalloc.get_traced_memory()[0]
res = eng.fit(frame, outcome="Y", treatment="A", covariates=["W1", "W2", "W3", "W4"])
gc.collect(); cur, peak = tracemalloc.get_traced_memory()
print("retained MiB", (cur-base)/2**20, "traced peak MiB", (peak-base)/2**20)
r = res.single() if hasattr(res,'single') else res
def walk(o, seen, depth=0, path="r"):
    out=[]
    if id(o) in seen or depth>7: return out
    seen.add(id(o))
    if isinstance(o, np.ndarray):
        if o.nbytes>n*4: out.append((o.nbytes, path))
        return out
    if isinstance(o,(str,bytes,int,float,type(None))): return out
    if isinstance(o, dict): items=list(o.items())
    elif isinstance(o,(list,tuple)): items=list(enumerate(o))
    elif hasattr(o,'__dict__'): items=list(vars(o).items())
    elif hasattr(o,'__slots__'): items=[(s,getattr(o,s,None)) for s in o.__slots__]
    else: return out
    for k,v in items: out+=walk(v,seen,depth+1,f"{path}.{k}")
    return out
big=walk(r,set())
import collections
agg=collections.Counter()
for b,p in big:
    import re; agg[re.sub(r"\.\d+", ".#", p)]+=b
tot=sum(agg.values()); print("reachable big arrays MiB", tot/2**20)
for k,v in agg.most_common(25): print(f"{v/2**20:8.1f} {k}")
