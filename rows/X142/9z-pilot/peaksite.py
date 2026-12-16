"""X142 9z pilot: the top allocation sites live at the largest traced point seen by a probe."""
import sys, os, tracemalloc, warnings
warnings.simplefilter("ignore")
H = "/home/user/cleverly-beta-plans/external-review/library-audit-2026-12-06"
sys.path.insert(0, H); os.chdir(H)
from harness import data as hd, learners as hl
from harness.routes import Context, resolve
import numpy as np
route, n, p = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
frame, truth = hd.make("point", n=n, p=p, treatment="continuous", outcome="binary")
ctx = Context(frame=frame, truth=truth, learners=hl.learner_set("L0"), options={"density_bins": int(sys.argv[4])} if len(sys.argv) > 4 else {})
w = resolve(f"../../rows/X142/X158-scale/dose_routes.py:{route}", H)(ctx)
w.plan()
best = [0, None]
def probe():
    cur = tracemalloc.get_traced_memory()[0]
    if cur > best[0]:
        best[0] = cur; best[1] = tracemalloc.take_snapshot()
import cleverly.learners._fitting as lf
from cleverly.estimators import _nuisance as nu
orig_pm, orig_pp = lf.predict_mean, nu.predict_probabilities if hasattr(nu, "predict_probabilities") else None
count = [0]
def pm(*a, **k):
    count[0] += 1
    if count[0] % 25 == 0: probe()
    return orig_pm(*a, **k)
nu.predict_mean = pm
tracemalloc.start(12)
base = tracemalloc.get_traced_memory()[0]
w.fit()
probe()
print("peak MB", (tracemalloc.get_traced_memory()[1]-base)/2**20, "probe best MB", (best[0]-base)/2**20)
for s in best[1].statistics("traceback")[:8]:
    print(f"{s.size/2**20:8.1f} MB", " <- ".join(f"{os.path.basename(f.filename)}:{f.lineno}" for f in s.traceback[-5:]))
