"""X169 p04: peak memory of one full-set censoring (g2) and treatment (g1) candidate fit.

The greedy path ends at the full term set, so every path reaches this fit. Usage:
python p04_g2_memory.py N P FOLDS   (run from the audit folder with PYTHONPATH=$PWD; OMP=1)
"""
import resource
import sys
import time

import numpy as np

from harness.data import discrete_survival

from cleverly.learners.crossfit import Folds, make_folds
from cleverly.longitudinal import LongitudinalData
from cleverly.longitudinal.collaborative import TREATMENT_TERM, _Mechanisms


def rss_gb() -> float:
    with open("/proc/self/status") as fh:
        for line in fh:
            if line.startswith("VmRSS"):
                return int(line.split()[1]) / 1e6
    return float("nan")


n, p, folds = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
frame, truth = discrete_survival(n, p, categorical="codes", n_truth=2000)
d = truth.design
data = LongitudinalData.from_time_to_event(
    frame, time=d["time"], event=d["event"], treatment=d["treatment"], baseline=list(d["baseline"]),
    grid=tuple(range(1, int(frame["T"].max()) + 1)),
)
x_bytes = frame.memory_usage(deep=True).sum() / 1e9
outer = make_folds(n, folds, random_state=0) if folds > 1 else Folds.single(n)
print(f"n={n} p={p} outer folds={folds} frame={x_bytes:.3f} GB rss before={rss_gb():.2f} GB", flush=True)
mech = _Mechanisms(data, outer, (0.01, 1.0))
terms = tuple(data.baseline_names)
base = rss_gb()
t0 = time.perf_counter()
mech.retention("full", None, (TREATMENT_TERM, *terms))
t1 = time.perf_counter()
peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6
print(f"g2 full set: {t1 - t0:.1f} s, peak RSS {peak:.2f} GB, above start {peak - base:.2f} GB", flush=True)
mech.treatment("full", None, terms)
peak2 = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6
print(f"g1 full set: {time.perf_counter() - t1:.1f} s, peak RSS {peak2:.2f} GB", flush=True)
at_risk = int(np.asarray(mech.eligible).sum())
print(f"at-risk person-nodes {at_risk}; one float64 design copy {at_risk * (p + 20) * 8 / 1e9:.2f} GB")
