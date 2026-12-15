"""P10: where a C-TMLE fit's memory sits: the analysis path's candidates, each selection fold's
path, and each selector's cache. Patches _Selector.cross_validate to measure, n = 20,000, p = 40,
LogisticRegression learners, default 5 selection folds; greedy and ordered, in sample and
cross-fitted. Sizes are the bytes of distinct NumPy arrays reachable from each object."""
import sys, time, tracemalloc, warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from scipy.special import expit
from sklearn.linear_model import LogisticRegression
from cleverly import CausalStudy, PointTreatment, ATE, CollaborativeTMLEMethod, CrossFitting
import cleverly.estimators.ctmle as ct

def nbytes(obj, seen, depth=0):
    if id(obj) in seen or depth > 6: return 0
    seen.add(id(obj))
    if isinstance(obj, np.ndarray):
        base = obj if obj.base is None else obj.base
        if isinstance(base, np.ndarray) and id(base) not in seen and base is not obj:
            seen.add(id(base)); return base.nbytes
        return obj.nbytes if obj.base is None else 0
    if isinstance(obj, (str, bytes, int, float, bool, type(None))): return 0
    if isinstance(obj, dict): return sum(nbytes(v, seen, depth + 1) for v in obj.values())
    if isinstance(obj, (list, tuple, set)): return sum(nbytes(v, seen, depth + 1) for v in obj)
    d = getattr(obj, "__dict__", None)
    total = 0
    if d is not None: total += sum(nbytes(v, seen, depth + 1) for v in d.values())
    for s in getattr(type(obj), "__slots__", ()) or ():
        if hasattr(obj, s): total += nbytes(getattr(obj, s), seen, depth + 1)
    return total

log = []
orig_cv = ct._Selector.cross_validate
orig_build = ct._Selector.build_path
def build(self, train, tag):
    path = orig_build(self, train, tag)
    seen = set(); pb = sum(nbytes(c, seen) for c in path)
    cb = sum(v.nbytes for v in self._cache.values())
    log.append((tag, len(path), pb / 1e6, len(self._cache), cb / 1e6))
    return path
ct._Selector.build_path = build

n, p = 20000, 40
rng = np.random.default_rng(1); W = rng.normal(size=(n, p))
a = rng.binomial(1, expit(0.4 * W[:, 0] + 0.4 * W[:, 1]))
y = rng.binomial(1, expit(a + W[:, 0] + W[:, 2] - 0.5)).astype(float)
f = pd.DataFrame(W, columns=[f"W{j}" for j in range(p)]); f["A"] = a; f["Y"] = y
st = CausalStudy(f, design=PointTreatment(outcome="Y", treatment="A", adjustment=tuple(f.columns[:p])))
L = dict(outcome_learner=LogisticRegression(max_iter=500), treatment_learner=LogisticRegression(max_iter=500))
for strategy in ("ordered", "greedy"):
    for cf in (False, True):
        log.clear(); tracemalloc.start(); t = time.time()
        m = CollaborativeTMLEMethod(strategy=strategy, cross_fitting=CrossFitting(enabled=cf))
        r = st.estimate(ATE(), method=m, random_state=0, **L)
        cur, peak = tracemalloc.get_traced_memory(); tracemalloc.stop()
        print(f"{strategy} cross_fit={cf}: {time.time()-t:.0f}s psi={r['ate'].psi:.6f} traced peak {peak/1e6:.0f} MB, branches {len(log)}")
        for tag, k, pb, ce, cb in log[:3]:
            print(f"   {tag}: path {k} candidates {pb:.1f} MB ({pb/k:.2f} MB each = {pb/k/(n*8/1e6):.1f} n-vectors); cache {ce} entries {cb:.1f} MB")
        tot_p = sum(x[2] for x in log); tot_c = sum(x[4] for x in log)
        print(f"   all branches: paths {tot_p:.0f} MB, caches {tot_c:.0f} MB")
