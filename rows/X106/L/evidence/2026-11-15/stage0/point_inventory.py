import sys, time, pickle, dataclasses
import numpy as np
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import ATE, CausalStudy, PointTreatment
from cleverly.datasets import make_linear_ate

def deep(obj, memo):
    if id(obj) in memo: return 0
    memo.add(id(obj))
    if isinstance(obj, np.ndarray):
        return obj.nbytes + (deep(obj.base, memo) if isinstance(obj.base, np.ndarray) else 0)
    s = sys.getsizeof(obj)
    if isinstance(obj, (str, bytes, int, float, bool, type(None))): return s
    if isinstance(obj, dict):
        return s + sum(deep(k, memo) + deep(v, memo) for k, v in obj.items())
    if isinstance(obj, (tuple, list, set, frozenset)):
        return s + sum(deep(v, memo) for v in obj)
    mod = type(obj).__module__
    if mod.startswith("pandas"):
        try: return int(obj.memory_usage(deep=True).sum())
        except Exception: return int(obj.memory_usage(deep=True))
    if mod.startswith("polars"): return obj.estimated_size()
    if mod.startswith(("sklearn",)): return s
    d = getattr(obj, "__dict__", None)
    if d is not None: s += deep(d, memo)
    for slot in getattr(type(obj), "__slots__", ()) or ():
        if hasattr(obj, slot): s += deep(getattr(obj, slot), memo)
    return s

n = int(sys.argv[1]); refits = len(sys.argv) > 2
frame, _ = make_linear_ate(n=n, seed=7)
res = CausalStudy(frame, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1","W2","W3","W4"))).identify(ATE()).estimate(
    outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(max_iter=1000), cross_fit=False, random_state=None)
t=time.time()
rep = res.assess(include_refits=refits, include_retargets=True)
print("assess", time.time()-t)
memo=set()
# pre-seed memo with result fields (excluding cache) to measure exclusive bytes
for f in dataclasses.fields(res):
    if f.name != "assessment_cache": deep(getattr(res, f.name), memo)
tot=0
for k, v in res.assessment_cache.items():
    b = deep(v, memo); tot += b
    print(f"{b:>12,} {type(v).__name__:30} {k[:110]}")
print("total exclusive", f"{tot:,}", "pickle", f"{len(pickle.dumps(res.assessment_cache)):,}")
