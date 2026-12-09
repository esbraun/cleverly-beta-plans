"""X137 part 3 attribution: live allocations at the traced peak of an X165 route.

Usage: peak_probe.py ROUTE N P [nodes=K]. ROUTE is snmm, blip or learned (X165's
``x165_routes.py``, L0, its data). Runs a warm fit, then the fit under tracemalloc with a sampler
thread that snapshots the live set at its high-water mark, and groups live bytes by the innermost
frame inside ``cleverly`` in n-vectors (8 n bytes) and the route's designs.
"""
import sys, threading, time, tracemalloc, warnings
from collections import Counter

sys.path.insert(0, "/home/user/cleverly-beta-plans/external-review/library-audit-2026-12-06")
sys.path.insert(0, "/tmp/x137/x165")
from harness import data as hdata  # noqa: E402
from harness.learners import learner_set  # noqa: E402
from harness.routes import Context  # noqa: E402
import x165_routes  # noqa: E402

route, n, p = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
extra = dict(a.split("=") for a in sys.argv[4:])
data = {"snmm": {"censoring": False}, "blip": {"censoring": False}, "learned": {"nodes": 2}}[route]
data.update({k: int(v) for k, v in extra.items() if k == "nodes"})
frame, truth = hdata.make("longitudinal", n=n, p=p, **data)
ctx = Context(frame=frame, truth=truth, learners=learner_set("L0"), options={})
work = getattr(x165_routes, route)(ctx)
warnings.simplefilter("ignore")
work.fit()
design = work.design_bytes
best = {"bytes": 0, "snap": None}
stop = threading.Event()


def sampler():
    while not stop.is_set():
        cur = tracemalloc.get_traced_memory()[0] - base
        if cur > best["bytes"] * 1.01:
            best["snap"] = tracemalloc.take_snapshot()
            best["bytes"] = cur
        time.sleep(0.005)


tracemalloc.start(40)
base = tracemalloc.get_traced_memory()[0]
thread = threading.Thread(target=sampler, daemon=True)
thread.start()
work.fit()
stop.set()
thread.join()
peak = tracemalloc.get_traced_memory()[1] - base
tracemalloc.stop()
vec = 8 * n
print(f"{route} n {n} p {p} {extra}: traced peak {peak/1e6:.1f} MB ({peak/design:.2f} designs of "
      f"{design/vec:.0f} n-vectors), snapshot at {best['bytes']/1e6:.1f} MB")
groups: Counter = Counter()
for stat in best["snap"].statistics("traceback"):
    site = None
    for fr in reversed(list(stat.traceback)):
        if "/cleverly/" in fr.filename and "site-packages" not in fr.filename:
            site = f"{fr.filename.split('/cleverly/')[-1]}:{fr.lineno}"
            break
    groups[site or "other"] += stat.size
total = sum(groups.values())
print(f"live {total/1e6:.1f} MB = {total/vec:.0f} n-vectors = {total/design:.2f} designs")
for site, size in groups.most_common(30):
    print(f"{size/vec:8.1f} n-vec {size/design:6.2f} designs  {site}")
# Callers of the three largest sites: the chain of cleverly frames (innermost first, up to 5).
for site, _ in groups.most_common(3):
    chains: Counter = Counter()
    for stat in best["snap"].statistics("traceback"):
        frames = [fr for fr in reversed(list(stat.traceback))
                  if "/cleverly/" in fr.filename and "site-packages" not in fr.filename]
        if frames and f"{frames[0].filename.split('/cleverly/')[-1]}:{frames[0].lineno}" == site:
            chains[" < ".join(f"{fr.filename.split('/cleverly/')[-1].split('/')[-1]}:{fr.lineno}"
                              for fr in frames[:5])] += stat.size
    print(f"callers of {site}:")
    for chain, size in chains.most_common(8):
        print(f"  {size/vec:8.1f} n-vec  {chain}")
