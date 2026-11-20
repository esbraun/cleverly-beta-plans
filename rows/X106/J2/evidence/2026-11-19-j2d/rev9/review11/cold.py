"""Review 11: independent cold probes. Usage: cold.py OUT CASE_JSON N JOBS (one fresh process per call).
Same measurement as coldworkers.py (20 ms poll of parent rise + children's full RSS), plus the guard's
counts (spied) so the rev 11 formula can be evaluated on the model draw."""
import dataclasses, gc, json, sys, threading, time, tracemalloc, warnings
import psutil
E = "/home/user/cleverly-beta-plans/rows/X106/J2/evidence/2026-11-19-j2d/rev9"
sys.path.insert(0, E)
from cases import DEFAULTS, build
from cleverly.longitudinal import _memory_guard as G
G.CONSTANTS.update(json.load(open(E + "/constants.json"))); G.MARGIN = 1.35
rec = []
real = G.fit_counts
def spy(*a, **k):
    c = real(*a, **k); rec.append(c); return c
G.fit_counts = spy
G.check_fit.__globals__["fit_counts"] = spy
out, key, n, jobs = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
case = {**DEFAULTS, **json.loads(key), "n_jobs": jobs}
me = psutil.Process()
engine, call = build(case, n)
gc.collect(); before = me.memory_info().rss
best = {"sum": 0, "parent": 0, "children": 0, "count": 0}
stop = threading.Event()
def poll():
    while not stop.is_set():
        try:
            parent = me.memory_info().rss - before; kids = 0; cnt = 0
            for c in me.children(recursive=True):
                try: kids += c.memory_info().rss; cnt += 1
                except psutil.Error: pass
            if parent + kids > best["sum"]:
                best.update(sum=parent + kids, parent=parent, children=kids, count=cnt)
        except psutil.Error: pass
        time.sleep(0.02)
t = threading.Thread(target=poll, daemon=True); t.start()
tracemalloc.start(); base = tracemalloc.get_traced_memory()[0]
status = "ok"
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    try: call()
    except Exception as e: status = f"{type(e).__name__}: {str(e)[:200]}"
traced = tracemalloc.get_traced_memory()[1] - base
tracemalloc.stop(); stop.set(); t.join()
idle = []
for c in me.children(recursive=True):
    try: idle.append(c.memory_info().rss)
    except psutil.Error: pass
counts = dataclasses.asdict(rec[0]) if rec else None
r = dict(case=key, n=n, n_jobs=jobs, status=status, parent_traced=traced, parent_part=best["parent"],
         children_part=best["children"], children_at_peak=best["count"], adjusted=max(best["parent"], traced) + best["children"],
         idle_children=idle, counts=counts, draw=G.draw_bytes(rec[0]) if rec else None)
open(out, "a").write(json.dumps(r) + "\n")
print(json.loads(key), n, jobs, status, round(r["adjusted"]/2**20,1), "MiB adj;", len(idle), "children idle", [round(x/2**20) for x in idle], flush=True)
