"""X137 part 2b: bytes of numpy arrays a fitted result retains, each buffer counted once.

Usage: retained.py MODEL N P [pooled] [cf0]. Fits X168's survival route (L0) once warm, then
once under tracemalloc, and reports the traced peak, the result's retained array bytes (walking
every object reachable from the result, numpy buffers deduplicated by their owning base), and
the peak less the retained bytes, in designs (8 n (p + 1) bytes).
"""
import gc, json, sys, tracemalloc, warnings

import numpy as np

sys.path.insert(0, "/home/user/cleverly-beta-plans/external-review/library-audit-2026-12-06")
sys.path.insert(0, "/home/user/cleverly-beta-plans/rows/X168/probes")
from harness import data as hdata  # noqa: E402
from harness.learners import learner_set  # noqa: E402
from harness.routes import Context  # noqa: E402
import survival_route  # noqa: E402


def retained_bytes(root, exclude=()):
    seen, buffers = set(map(id, exclude)), {}
    stack = [root]
    skip = (type, type(sys), type(retained_bytes))
    while stack:
        obj = stack.pop()
        if id(obj) in seen or isinstance(obj, skip):
            continue
        seen.add(id(obj))
        if isinstance(obj, np.ndarray):
            owner = obj
            while isinstance(owner.base, np.ndarray):
                owner = owner.base
            if owner.base is None:
                buffers[id(owner)] = owner.nbytes
            stack.append(owner)
            continue
        stack.extend(gc.get_referents(obj))
    return sum(buffers.values())


model, n, p = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
opts = {"model": model, "pooled": "pooled" in sys.argv[4:], "cross_fit": "cf0" not in sys.argv[4:]}
frame, truth = hdata.make("discrete_survival", n=n, p=p, categorical="codes", n_truth=2000)
ctx = Context(frame=frame, truth=truth, learners=learner_set("L0"), options=opts)
work = survival_route.build(ctx)
warnings.simplefilter("ignore")
work.fit()
gc.collect()
tracemalloc.start()
base = tracemalloc.get_traced_memory()[0]
result = work.fit()
current, peak = tracemalloc.get_traced_memory()
tracemalloc.stop()
peak -= base
# The data container the study builds is the input, not a record: exclude what the frame and
# the study already held before the fit by excluding the result's panel separately.
raw = getattr(result, "result", result)
data = getattr(raw, "data", None)
total = retained_bytes(result)
panel = retained_bytes(data) if data is not None else 0
design = 8 * n * (p + 1)
out = dict(model=model, n=n, p=p, opts=opts, peak=peak, retained=total, panel=panel,
           records=total - panel, live_after=current - base,
           peak_designs=peak / design, records_designs=(total - panel) / design,
           excess_designs=(peak - (total - panel)) / design)
print(json.dumps(out))
