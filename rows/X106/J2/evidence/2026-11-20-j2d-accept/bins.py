"""J2d acceptance: traced peak of continuous-node fits at the registered studies' 320 density bins
(longitudinal_mtp, longitudinal_sdr), against the guard's prediction.  Usage: bins.py > bins.out"""
import os, sys, tracemalloc, warnings
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "2026-11-19-j2d", "rev9"))
from cleverly.longitudinal import _memory_guard as mg
from cases import build
seen = {}
real = mg.check_fit
def grab(estimator, data, **counts):
    c = mg.fit_counts(estimator, data, **counts); seen["c"] = c
    return real(estimator, data, **counts)
import cleverly.longitudinal.estimator as est
est._memory_guard.check_fit = grab
for e in ("mtp", "sdr_mtp"):
    for B in (20, 80, 160, 320):
        _, call = build(dict(est=e, T=2, R=4, folds=1, H=1, B=B), 2000)
        tracemalloc.start(); tracemalloc.reset_peak()
        with warnings.catch_warnings():
            warnings.simplefilter("ignore"); call()
        peak = tracemalloc.get_traced_memory()[1]; tracemalloc.stop()
        c = seen["c"]; pred = mg.predicted_bytes(c)
        print(f"{e:8s} n 2000 T 2 R 4 B {B:3d}  traced {peak/2**20:8.1f} MiB  predicted {pred/2**20:9.1f} MiB  ratio {pred/peak:6.2f}  outside: {mg.outside_range(c)}", flush=True)
