import json, sys, tracemalloc, warnings
import numpy as np, pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
import cleverly.estimators.dose_response as dr
import cleverly.estimators._nuisance as nu
from cleverly.dose_response import DoseResponse
from cleverly.estimators import DoseResponseTMLE
warnings.simplefilter("ignore")
n, bins, pairs, strata, jobs = int(sys.argv[1]), (None if sys.argv[2] == "grow" else int(sys.argv[2])), int(sys.argv[3]), sys.argv[4] == "1", int(sys.argv[5])
rng = np.random.default_rng(1)
w = rng.normal(size=(n, 3)); a = np.clip(1.5 + 0.6 * w[:, 0] + rng.normal(size=n), 0, 3)
f = pd.DataFrame(w, columns=["W0", "W1", "W2"]); f["A"] = a
f["Y"] = (0.3 + 0.2 * a + 0.2 * w[:, 1] + rng.normal(size=n) > 0.6).astype(float) if len(sys.argv) > 6 else 0.3 + 0.2 * a + 0.2 * w[:, 1] + rng.normal(size=n); f["V"] = (w[:, 2] > 0).astype(float)
curve = DoseResponse(doses=tuple(np.linspace(0.6, 2.4, pairs)), bandwidths=(0.5,), support=(0.3, 2.7))
st = {}
orig_cfc = nu.cross_fit_companion
def cfc(*a_, **k):
    if k.get("node_designs"):
        st["base"] = tracemalloc.get_traced_memory()[0]; tracemalloc.reset_peak()
    return orig_cfc(*a_, **k)
nu.cross_fit_companion = cfc
orig_b = dr.simultaneous_bands
def band(*a_, **k):
    out = orig_b(*a_, **k)
    st["peak"] = tracemalloc.get_traced_memory()[1] - st["base"]
    return out
dr.simultaneous_bands = band
orig_pre = dr.DoseResponseTMLE._preflight_memory
def pre(self, data, n_nodes, rule_nodes):
    cells = len(self.curve.pairs) * (1 if data.strata is None else int(data.n_strata))
    st["predicted"] = dr.node_memory(n=data.n, n_nodes=n_nodes, rule_nodes=rule_nodes, width=data.covariates.shape[1] + 1,
                                     cells=cells, n_jobs=self.n_jobs, n_folds=self.n_folds)
    st["K"] = n_nodes
    return orig_pre(self, data, n_nodes, rule_nodes)
dr.DoseResponseTMLE._preflight_memory = pre
est = DoseResponseTMLE(curve, outcome_learner=(LogisticRegression(max_iter=300) if len(sys.argv) > 6 else LinearRegression()), treatment_learner=LogisticRegression(max_iter=300),
                       **({} if len(sys.argv) > 6 else dict(q_bounds=(-6.0, 7.0), fluctuation="linear")), density_bins=bins, random_state=0, n_jobs=jobs)
tracemalloc.start()
est.fit(f, outcome="Y", treatment="A", covariates=["W0", "W1", "W2", "V"], strata=["V"] if strata else None)
st.pop("base")
st.update(n=n, bins=bins, pairs=pairs, strata=strata, ratio=st["predicted"] / st["peak"])
print(json.dumps(st))
