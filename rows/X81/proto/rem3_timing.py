"""X81 plan rev 4, 5.1: one-thread CPU time of the gate's four single-draw `pd_known` fits.

The fits are the gate's own (`canonical_adaptive_iptw.FITS`, the `pd_known` scene), so the
extended sizing input reproduces the gate's single-draw cells exactly. The repeats=5 fits are
timed by review2_timing.py. Run from cleverly-tmle with
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 .venv/bin/python <this file>"""
import os, sys, time, warnings
import numpy as np
warnings.simplefilter("ignore")
sys.path.insert(0, "/home/user/cleverly-tmle")
from tests.studies import canonical_adaptive_iptw as s

NAMES = ("pd_arms", "pd_arms_one_step", "pd_regimes", "pd_regimes_one_step")
s.FITS["pd_arms"](s.draw_frame("pd", 2000, 99), 2000, 99)
total = 0.0
for name in NAMES:
    w, c = [], []
    for i in range(5):
        f = s.draw_frame("pd", 2000, 10 + i)
        t0, p0 = time.perf_counter(), time.process_time()
        s.FITS[name](f, 2000, i)
        w.append(time.perf_counter() - t0); c.append(time.process_time() - p0)
    total += float(np.median(c))
    print(f"{name:20s} wall {np.median(w):.2f}s cpu {np.median(c):.2f}s threads={os.environ.get('OMP_NUM_THREADS')}")
print(f"gate single-draw frame (four fits): cpu {total:.2f}s")
