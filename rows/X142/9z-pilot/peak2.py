"""Sample traced memory every 0.5 s; snapshot at each new max (5% steps). Prints top sites at the max."""
import sys, os, warnings, threading, time, tracemalloc
warnings.simplefilter("ignore")
H = "/home/user/cleverly-beta-plans/external-review/library-audit-2026-12-06"
sys.path.insert(0, H); os.chdir(H)
from harness import data as hd, learners as hl
from harness.routes import Context, resolve
route, n = sys.argv[1], int(sys.argv[2])
frame, truth = hd.make("point", n=n, p=100, treatment="continuous", outcome="binary")
ctx = Context(frame=frame, truth=truth, learners=hl.learner_set("L0"), options={"density_bins": 17}, max_memory_bytes=14_000_000_000)
w = resolve(f"../../rows/X142/X158-scale/dose_routes.py:{route}", H)(ctx)
w.plan()
best = [0, None, 0.0]; stop = [False]
tracemalloc.start(10)
base = tracemalloc.get_traced_memory()[0]; t0 = time.time()
def sampler():
    while not stop[0]:
        cur = tracemalloc.get_traced_memory()[0]
        if cur > best[0] * 1.05:
            best[0] = cur; best[2] = time.time() - t0; best[1] = tracemalloc.take_snapshot()
        time.sleep(0.5)
th = threading.Thread(target=sampler, daemon=True); th.start()
w.fit()
stop[0] = True; th.join()
print("traced peak GB", (tracemalloc.get_traced_memory()[1]-base)/1e9, "sampled best GB", (best[0]-base)/1e9, "at s", best[2], "of", time.time()-t0)
for s in best[1].statistics("traceback")[:12]:
    print(f"{s.size/1e6:9.1f} MB", " <- ".join(f"{os.path.basename(f.filename)}:{f.lineno}" for f in s.traceback[-6:]))
