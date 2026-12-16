"""X142 9z pilot: tracemalloc peak and the largest live allocations at the peak, curve or MSM."""
import sys, os, tracemalloc, warnings, json
warnings.simplefilter("ignore")
H = "/home/user/cleverly-beta-plans/external-review/library-audit-2026-12-06"
sys.path.insert(0, H); os.chdir(H)
from harness import data as hd, learners as hl
from harness.routes import Context, resolve
route, n, p = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
bins = int(sys.argv[4]) if len(sys.argv) > 4 else None
frame, truth = hd.make("point", n=n, p=p, treatment="continuous", outcome="binary")
ctx = Context(frame=frame, truth=truth, learners=hl.learner_set("L0"),
              options={"density_bins": bins} if bins else {})
w = resolve(f"../../rows/X142/X158-scale/dose_routes.py:{route}", H)(ctx)
w.plan()
import numpy as np
design = 8 * n * (len(truth.design["adjustment"]))
peak_snap = [None, 0]
tracemalloc.start(25)
base = tracemalloc.get_traced_memory()[0]
# sample the snapshot at the peak by hooking numpy-heavy calls is costly; take the peak only
w.fit()
cur, peak = tracemalloc.get_traced_memory()
print(json.dumps({"route": route, "n": n, "p": p, "bins": bins, "peak_MB": round((peak - base) / 2**20, 1)}))
