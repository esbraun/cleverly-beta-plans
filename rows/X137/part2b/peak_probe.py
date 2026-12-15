"""X137 part 2b attribution: live allocations at the traced peak of X168's survival route.

Usage: peak_probe.py MODEL N P [pooled] [cf0]. Runs a warm fit, then the fit twice under
tracemalloc: once for the peak, once with a sampler thread that snapshots the live set when it
first reaches 97% of that peak and again whenever it rises. Groups live bytes by the innermost
frame inside ``cleverly`` and prints them in n-vectors (8 n bytes) and designs (8 n (p+1)).
"""
import sys, threading, time, tracemalloc, warnings
from collections import Counter

sys.path.insert(0, "/home/user/cleverly-beta-plans/external-review/library-audit-2026-12-06")
sys.path.insert(0, "/home/user/cleverly-beta-plans/external-review/library-audit-2026-12-06/evidence/X168/probes")
from harness import data as hdata  # noqa: E402
from harness.learners import learner_set  # noqa: E402
from harness.routes import Context  # noqa: E402
import survival_route  # noqa: E402

model, n, p = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
opts = {"model": model, "pooled": "pooled" in sys.argv[4:], "cross_fit": "cf0" not in sys.argv[4:]}
frame, truth = hdata.make("discrete_survival", n=n, p=p, categorical="codes", n_truth=2000)
ctx = Context(frame=frame, truth=truth, learners=learner_set("L0"), options=opts)
work = survival_route.build(ctx)
warnings.simplefilter("ignore")
work.fit()

tracemalloc.start(40)
base = tracemalloc.get_traced_memory()[0]
work.fit()
peak = tracemalloc.get_traced_memory()[1] - base
tracemalloc.stop()

best = {"bytes": 0, "snap": None}
stop = threading.Event()


def sampler():
    while not stop.is_set():
        cur = tracemalloc.get_traced_memory()[0] - base2
        if cur >= 0.97 * peak and cur > best["bytes"]:
            best["snap"] = tracemalloc.take_snapshot()
            best["bytes"] = cur
        time.sleep(0.002)


tracemalloc.start(40)
base2 = tracemalloc.get_traced_memory()[0]
thread = threading.Thread(target=sampler, daemon=True)
thread.start()
work.fit()
stop.set()
thread.join()
peak2 = tracemalloc.get_traced_memory()[1] - base2
tracemalloc.stop()
vec, design = 8 * n, 8 * n * (p + 1)
print(f"model {model} n {n} p {p} opts {opts}: peak {peak/1e6:.1f} MB ({peak/design:.2f} designs), "
      f"second run {peak2/1e6:.1f} MB, snapshot at {best['bytes']/1e6:.1f} MB")
if best["snap"] is None:
    sys.exit("no snapshot near the peak")
best["snap"].dump(f"/tmp/x137/snap-{model}-{n}-{p}{'-pooled' if opts['pooled'] else ''}{'' if opts['cross_fit'] else '-cf0'}.pickle")
groups: Counter = Counter()
for stat in best["snap"].statistics("traceback"):
    frames = stat.traceback
    site = None
    for fr in reversed(list(frames)):  # most recent first
        if "/cleverly/" in fr.filename and "site-packages" not in fr.filename:
            site = f"{fr.filename.split('/cleverly/')[-1]}:{fr.lineno}"
            break
    groups[site or "other"] += stat.size
total = sum(groups.values())
print(f"live {total/1e6:.1f} MB = {total/vec:.0f} n-vectors = {total/design:.2f} designs")
for site, size in groups.most_common(30):
    print(f"{size/vec:8.1f} n-vec {size/design:6.2f} designs  {site}")
