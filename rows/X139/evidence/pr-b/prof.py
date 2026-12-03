"""Phase profile of ContinuousLongitudinalTMLE.fit: wall time and (optionally) tracemalloc peaks."""
import sys, time, tracemalloc, warnings, json, argparse
import numpy as np
sys.path.insert(0, "/home/user/cleverly-tmle")
warnings.simplefilter("ignore")
from tests.unit._continuous_longitudinal_support import simulate_ct, CT_COLUMNS
import tests.unit.test_continuous_longitudinal as T
from cleverly.survival import longitudinal as L
from cleverly.survival import _longitudinal_targeting as TG
from cleverly.survival import ContinuousLongitudinalTMLE

ap = argparse.ArgumentParser()
ap.add_argument("n", type=int); ap.add_argument("p", type=int)
ap.add_argument("--mem", action="store_true")
ap.add_argument("--crossfit", action="store_true")
ap.add_argument("--horizons", default="10,20")
a = ap.parse_args()

times = {}; peaks = {}; counts = {}; shapes = {}
stack = []
G = [0]
def wrap(owner, name, label=None):
    label = label or name
    f = getattr(owner, name)
    def g(*args, **kw):
        if a.mem:
            cur0 = tracemalloc.get_traced_memory()[0]
            G[0] = max(G[0], tracemalloc.get_traced_memory()[1])
            tracemalloc.reset_peak()
            stack.append(0)
        t0 = time.perf_counter()
        out = f(*args, **kw)
        dt = time.perf_counter() - t0
        times[label] = times.get(label, 0.0) + dt
        counts[label] = counts.get(label, 0) + 1
        if a.mem:
            absolute = max(tracemalloc.get_traced_memory()[1], stack.pop())
            G[0] = max(G[0], absolute)
            pk = absolute - cur0
            peaks[label] = max(peaks.get(label, 0), pk)
            if stack:
                stack[-1] = max(stack[-1], pk + cur0)
            tracemalloc.reset_peak()
        return out
    setattr(owner, name, g)

for nm in ["_fit_cap", "_prefix", "_node_base", "_fit_continuation", "_continuation_input", "_pass", "_influence", "_past_cap", "_followers_at_last"]:
    wrap(L._Fit, nm)
for nm in ["walk_node", "_evaluate", "_direction", "soft_outcome"]:
    wrap(TG, nm)
wrap(L, "build_result")
# record shapes
ob = L._Fit._node_base
def nb(self, *args, **kw):
    out = ob(self, *args, **kw)
    if out is not None:
        shapes.setdefault("nodes", []).append((out.k, int(out.visits.size)))
    return out
L._Fit._node_base = nb
oc = L._Fit._continuation_input
def ci(self, fits, r, base, model):
    out = oc(self, fits, r, base, model)
    shapes["cont_input"] = tuple(out.shape)
    return out
L._Fit._continuation_input = ci
orun = L._Fit.run
def run(self):
    r = orun(self)
    shapes.update(M=int(self.grid.size), U=int(self.visit_grid.size), caps=self.caps, P=len(self.targets), J=len(self.codes))
    return r
L._Fit.run = run

fr = simulate_ct(a.n, 1); rng = np.random.default_rng(0)
cols = dict(CT_COLUMNS); extra = [f"V{k}" for k in range(a.p - 2)]
ids = fr["id"].to_numpy(); vals = rng.normal(size=(ids.max() + 1, len(extra)))
for k, c in enumerate(extra): fr[c] = vals[ids, k]
cols["baseline"] = ["W1", "W2", *extra]
hz = [float(x) for x in a.horizons.split(",")]
settings = dict(regimes=T.REGIMES, reference="never", cross_fit=a.crossfit, random_state=0, **T.COX)
shapes["rows"] = int(len(fr))
if a.mem:
    tracemalloc.start()
    base = tracemalloc.get_traced_memory()[0]
    tracemalloc.reset_peak()
seen = {}
olp = L.longitudinal_peak_bytes
def lp(**kw):
    seen["pred"] = olp(**kw); seen["kw"] = kw; return seen["pred"]
L.longitudinal_peak_bytes = lp
t0 = time.perf_counter()
res = ContinuousLongitudinalTMLE(hz, **settings).fit(fr, **cols)
total = time.perf_counter() - t0
out = dict(n=a.n, p=a.p, crossfit=a.crossfit, total_s=round(total, 2),
           times={k: round(v, 2) for k, v in times.items()}, counts=counts, shapes=shapes,
           pred_mb=seen["pred"] / 2**20)
if a.mem:
    G[0] = max(G[0], tracemalloc.get_traced_memory()[1])
    out["peak_mb"] = (G[0] - base) / 2**20
    out["phase_peak_mb"] = {k: round(v / 2**20, 1) for k, v in peaks.items()}
    out["ratio_pred_over_peak"] = seen["pred"] / (G[0] - base)
import resource
out["maxrss_mb"]=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024
print(json.dumps(out, default=str))
