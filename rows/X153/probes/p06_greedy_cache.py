"""P06: the greedy search's propensity cache. Fits default greedy C-TMLE in sample on a
point law with p covariates, captures the _Selector, and reports the cache entries and bytes
against the mechanism fits and n. Shows the cache keeps one n-vector per candidate fit and
that most entries are never read again (hit count)."""
import sys, time, tracemalloc, warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from scipy.special import expit
from sklearn.linear_model import LogisticRegression
from cleverly import CausalStudy, PointTreatment, ATE, CollaborativeTMLEMethod, CrossFitting
import cleverly.estimators.ctmle as ct

grab = {}; orig_init = ct._Selector.__init__
def init(self, *a, **k):
    orig_init(self, *a, **k); grab.setdefault("sel", []).append(self)
ct._Selector.__init__ = init
hits = {"hit": 0, "miss": 0}; orig_prop = ct._Selector.propensity
def prop(self, covariates, train, tag):
    hits["hit" if (tag, covariates) in self._cache else "miss"] += 1
    return orig_prop(self, covariates, train, tag)
ct._Selector.propensity = prop

for n, p in ((5000, 20), (20000, 20), (20000, 40)):
    grab.clear(); hits.update(hit=0, miss=0)
    rng = np.random.default_rng(1); W = rng.normal(size=(n, p))
    a = rng.binomial(1, expit(0.4 * W[:, 0] + 0.4 * W[:, 1]))
    y = rng.binomial(1, expit(a + W[:, 0] + W[:, 2] - 0.5)).astype(float)
    f = pd.DataFrame(W, columns=[f"W{j}" for j in range(p)]); f["A"] = a; f["Y"] = y
    st = CausalStudy(f, design=PointTreatment(outcome="Y", treatment="A", adjustment=tuple(f.columns[:p])))
    tracemalloc.start(); t = time.time()
    r = st.estimate(ATE(), method=CollaborativeTMLEMethod(cross_fitting=CrossFitting(enabled=False)), random_state=0,
                    outcome_learner=LogisticRegression(max_iter=500), treatment_learner=LogisticRegression(max_iter=500))
    cur, peak = tracemalloc.get_traced_memory(); tracemalloc.stop()
    sel = grab["sel"][0]; nbytes = sum(v.nbytes for v in sel._cache.values())
    s = r.ctmle_selection
    print(f"n={n} p={p}: {time.time()-t:.0f}s mechanism_fits={s.mechanism_fits} cache entries={len(sel._cache)} "
          f"cache MB={nbytes/1e6:.1f} (n*8*entries={n*8*len(sel._cache)/1e6:.1f}) hits={hits['hit']} misses={hits['miss']} "
          f"traced peak MB={peak/1e6:.0f} selected size={len(s.path[s.selected]) if s.path[s.selected] else 0}")
