import json, sys, tracemalloc, warnings
import numpy as np, pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
import cleverly.estimators.dose_response as dr
from cleverly.dose_response import DoseResponse
from cleverly.estimators import DoseResponseTMLE
warnings.simplefilter("ignore")
n, bins, pairs, strata = int(sys.argv[1]), (None if sys.argv[2] == "grow" else int(sys.argv[2])), int(sys.argv[3]), sys.argv[4] == "1"
if len(sys.argv) > 5: dr.TILE_BYTES = int(sys.argv[5])
rng = np.random.default_rng(1)
w = rng.normal(size=(n, 3)); a = np.clip(1.5 + 0.6 * w[:, 0] + rng.normal(size=n), 0, 3)
f = pd.DataFrame(w, columns=["W0", "W1", "W2"]); f["A"] = a
f["Y"] = 0.3 + 0.2 * a + 0.2 * w[:, 1] + rng.normal(size=n); f["V"] = (w[:, 2] > 0).astype(float)
curve = DoseResponse(doses=tuple(np.linspace(0.6, 2.4, pairs)), bandwidths=(0.5,), support=(0.3, 2.7))
rec = []
orig = dr._node_pass
def node_pass(curve_, density, nodes, rule, offset, cells, codes, n_strata, **k):
    density._knots()
    base = tracemalloc.get_traced_memory()[0]; tracemalloc.reset_peak()
    out = orig(curve_, density, nodes, rule, offset, cells, codes, n_strata, **k)
    peak = tracemalloc.get_traced_memory()[1] - base
    K = rule.n_nodes
    height = max(64, dr.TILE_BYTES // (K * 8 * dr._TILE_ARRAYS) // 64 * 64)
    kept = sum(v.nbytes for v in out.integral.values())
    rec.append(dict(K=K, height=height, peak=peak, kept=kept, tile_arrays=(peak - kept) / (min(height, n) * K * 8)))
    return out
dr._node_pass = node_pass
orig_t = dr.DoseResponseTMLE._target
def tgt(self, *a_, **k):
    base = tracemalloc.get_traced_memory()[0]; tracemalloc.reset_peak()
    out = orig_t(self, *a_, **k)
    rec.append(dict(target_peak=tracemalloc.get_traced_memory()[1] - base, n=n, cells=len(out[0][0])))
    return out
dr.DoseResponseTMLE._target = tgt
orig_b = dr.simultaneous_bands
def band(*a_, **k):
    base = tracemalloc.get_traced_memory()[0]; tracemalloc.reset_peak()
    out = orig_b(*a_, **k)
    rec.append(dict(band_peak=tracemalloc.get_traced_memory()[1] - base))
    return out
dr.simultaneous_bands = band
est = DoseResponseTMLE(curve, outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(max_iter=300),
                       q_bounds=(-6.0, 7.0), fluctuation="linear", density_bins=bins, random_state=0)
tracemalloc.start()
est.fit(f, outcome="Y", treatment="A", covariates=["W0", "W1", "W2", "V"], strata=["V"] if strata else None)
print(json.dumps(rec))
