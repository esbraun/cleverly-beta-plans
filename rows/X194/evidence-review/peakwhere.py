"""Name the live allocations at the traced peak of one fit."""
import json, os, sys, threading, time, tracemalloc
sys.argv, c = [sys.argv[0]], json.loads(sys.argv[1])
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import probe
e, d = probe.build(dict(c, n=400, clusters=None, m=1, opts={})); e.fit(d)
e, d = probe.build(c)
# Sample when a wrapped phase returns: snapshot at each new maximum above the last by 3 MB.
from cleverly.inference import _projection_leverage as L
import numpy as np
best = [0, None]
tracemalloc.start(12)
stop = [False]
def watch():
    while not stop[0]:
        cur, _ = tracemalloc.get_traced_memory()
        if cur > best[0] * 1.03 + 1e5:
            best[0], best[1] = cur, tracemalloc.take_snapshot()
        time.sleep(0.0005)
t = threading.Thread(target=watch); t.start(); e.fit(d); stop[0] = True; t.join()
print("sampled", best[0] / 1e6, "true", tracemalloc.get_traced_memory()[1] / 1e6)
for s in best[1].statistics("traceback")[:16]:
    fr = [f for f in s.traceback if "cleverly" in f.filename or "x298" in f.filename][-3:]
    print(f"{s.size/1e6:7.2f} {s.count}", " < ".join(f"{f.filename.split('/')[-1]}:{f.lineno}" for f in reversed(fr)))
