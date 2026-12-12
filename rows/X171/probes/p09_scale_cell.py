"""X171 p09: one scale cell of the default fit (C6). Run under /usr/bin/time -v for peak RSS.

python <plans>/rows/X171/probes/p09_scale_cell.py <law: ct|ct_day> <n> <extra_p> [regimes=always,never] [max_memory_bytes|0] [n_jobs]
Extra covariates: extra_p baseline columns, 70% N(0,1) AR(1)-correlated, 30% binary, pure noise.
Prints the wall time, the share of it spent inside cleverly's Cox/logistic learner fits, the
grid size, and the memory guard's two predicted peaks.
"""
import sys, os, time, json, resource
import numpy as np
sys.path.insert(0, os.getcwd())
from tests.studies import continuous_time_longitudinal as study
from tests.studies import continuous_time_longitudinal_law as laws

law, n, extra = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
regimes = tuple(sys.argv[4].split(",")) if len(sys.argv) > 4 else ("always", "never")
budget = int(float(sys.argv[5])) if len(sys.argv) > 5 and float(sys.argv[5]) > 0 else None
n_jobs = int(sys.argv[6]) if len(sys.argv) > 6 else None
sampler = laws.sample_ct if law == "ct" else laws.sample_day
frame = sampler(n, 20261210)
cols = dict(laws.COLUMNS)
if extra:
    rng = np.random.default_rng(1)
    ids = frame["id"].to_numpy()
    z = np.empty((n, extra)); z[:, 0] = rng.normal(size=n)
    for j in range(1, extra):
        z[:, j] = 0.5 * z[:, j - 1] + np.sqrt(0.75) * rng.normal(size=n)
    nb = int(round(0.3 * extra))
    z[:, :nb] = (z[:, :nb] > 0).astype(float)
    for j in range(extra):
        frame[f"X{j}"] = z[ids, j]
    cols["baseline"] = list(cols["baseline"]) + [f"X{j}" for j in range(extra)]

# time spent in learner fits
from cleverly.survival import cox as hazards
import sklearn.linear_model as lm
spent = [0.0]
def wrap(cls, name):
    orig = getattr(cls, name)
    def inner(self, *a, **k):
        t = time.perf_counter()
        try:
            return orig(self, *a, **k)
        finally:
            spent[0] += time.perf_counter() - t
    setattr(cls, name, inner)
for cls in {getattr(hazards, c) for c in dir(hazards) if c in ("CoxHazard", "StratifiedNelsonAalen") and isinstance(getattr(hazards, c), type)}:
    if hasattr(cls, "fit"):
        wrap(cls, "fit")
wrap(lm.LogisticRegression, "fit")

est = study.engine(regimes)
if budget:
    est.max_memory_bytes = budget
if n_jobs:
    est.n_jobs = n_jobs
from cleverly.survival import longitudinal as L
captured = {}
orig_mem = L.longitudinal_memory
def spy(*a, **k):
    out = orig_mem(*a, **k); captured["guard"] = out; return out
L.longitudinal_memory = spy
t0 = time.perf_counter()
res = est.fit(frame, **cols)
wall = time.perf_counter() - t0
rec = res.record
print(json.dumps({"law": law, "n": n, "p": 3 + extra, "rows": len(frame), "regimes": regimes,
                  "wall_s": round(wall, 1), "learner_fit_s": round(spent[0], 1),
                  "grid_size": int(rec.grid_size), "caps": [int(c) for c in rec.caps],
                  "guard": str(captured.get("guard"))[:400],
                  "estimates": {str(k): [repr(float(e.psi)), repr(float(e.variance))] for k, e in res.items()},
                  "n_jobs": n_jobs, "budget": budget,
                  "labels": sorted({e.support.label for e in res.values()}),
                  "peak_rss_mb": round(max(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                                           resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss) / 1024)}))
