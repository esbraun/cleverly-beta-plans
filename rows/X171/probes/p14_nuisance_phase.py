"""X171 p14: peak memory of the nuisance phase alone at p = 100 (findings review 1, gap G1).

python <plans>/rows/X171/probes/p14_nuisance_phase.py <n> <extra_p>
Runs the default fit on law CT with extra_p baseline noise columns (as p09) and stops right after
the nuisance fits (the hazards, visit intensity, censoring and treatment models), before the
continuation fits and the walk. Prints the wall time, the peak RSS and the guard's predicted
nuisance-phase bytes, read through the same longitudinal_memory call the fit makes.
"""
import sys, os, time, json, resource
import numpy as np
sys.path.insert(0, os.getcwd())
from tests.studies import continuous_time_longitudinal as study
from tests.studies import continuous_time_longitudinal_law as laws
from cleverly.survival import longitudinal as L

n, extra = int(sys.argv[1]), int(sys.argv[2])
frame = laws.sample_ct(n, 20261210)
cols = dict(laws.COLUMNS)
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
base = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024

class Stop(Exception):
    pass

guard = {}
orig_mem = L.longitudinal_memory
def spy(*a, **k):
    out = orig_mem(*a, **k)
    guard.update(streamed_MB=out.streamed / 1e6, whole_MB=out.whole / 1e6)
    return out
L.longitudinal_memory = spy
def stop(*a, **k):
    raise Stop
L.default_cutoff = stop  # first call after the nuisance fits (longitudinal.py:1954)

est = study.engine(("always", "never"))
t = time.perf_counter()
try:
    est.fit(frame, **cols)
    reached = False
except Stop:
    reached = True
print(json.dumps({"n": n, "p": 3 + extra, "rows": len(frame), "stopped_after_nuisance": reached,
                  "wall_s": round(time.perf_counter() - t, 1),
                  "frame_MB": round(frame.memory_usage(deep=True).sum() / 1e6, 1),
                  "rss_before_fit_MB": round(base, 1),
                  "peak_rss_MB": round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 1),
                  **guard}))
