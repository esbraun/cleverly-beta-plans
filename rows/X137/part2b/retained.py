"""X137 part 2b: bytes of numpy arrays a fitted result retains, each buffer counted once.

Usage: retained.py MODEL N P [pooled] [cf0]. Fits X168's survival route (L0) once warm, then
once under tracemalloc, and reports the traced peak, the result's retained records (numpy buffers
reachable from the result, deduplicated by owning base, counted only when allocated during the
traced fit), the records by allocation site, and the peak less the records, all raw and in
designs (8 n (p + 1) bytes).
"""
import gc, json, sys, tracemalloc, warnings

import numpy as np

sys.path.insert(0, "/home/user/cleverly-beta-plans/external-review/library-audit-2026-12-06")
sys.path.insert(0, "/home/user/cleverly-beta-plans/external-review/library-audit-2026-12-06/evidence/X168/probes")
from harness import data as hdata  # noqa: E402
from harness.learners import learner_set  # noqa: E402
from harness.routes import Context  # noqa: E402
import survival_route  # noqa: E402


def retained_buffers(root, exclude=()):
    """Owning numpy buffers reachable from root, keyed by id, each counted once."""
    seen, buffers = set(map(id, exclude)), {}
    stack = [root]
    skip = (type, type(sys), type(retained_buffers))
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
                buffers[id(owner)] = owner
            stack.append(owner)
            continue
        stack.extend(gc.get_referents(obj))
    return buffers


def site(owner):
    """Innermost cleverly frame of the buffer's allocation, or None if it predates the fit."""
    trace = tracemalloc.get_object_traceback(owner)
    if trace is None:
        return None
    for frame in reversed(list(trace)):
        if "/cleverly/" in frame.filename:
            return f"{frame.filename.split('/cleverly/')[-1]}:{frame.lineno}"
    return f"{trace[0].filename.rsplit('/', 1)[-1]}:{trace[0].lineno}"


model, n, p = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
opts = {"model": model, "pooled": "pooled" in sys.argv[4:], "cross_fit": "cf0" not in sys.argv[4:]}
frame, truth = hdata.make("discrete_survival", n=n, p=p, categorical="codes", n_truth=2000)
ctx = Context(frame=frame, truth=truth, learners=learner_set("L0"), options=opts)
work = survival_route.build(ctx)
warnings.simplefilter("ignore")
work.fit()
gc.collect()
tracemalloc.start(25)
base = tracemalloc.get_traced_memory()[0]
result = work.fit()
current, peak = tracemalloc.get_traced_memory()
peak -= base
# Records are only the buffers allocated during the traced fit (review R8): a buffer the frame,
# the study or the panel held before the fit has no traceback and was never in the peak.
buffers = retained_buffers(result)
by_site, before = {}, 0
for owner in buffers.values():
    where = site(owner)
    if where is None:
        before += owner.nbytes
        continue
    entry = by_site.setdefault(where, [0, 0, set()])
    entry[0] += owner.nbytes
    entry[1] += 1
    entry[2].add(f"{owner.dtype}{list(owner.shape)}")
tracemalloc.stop()
records = sum(entry[0] for entry in by_site.values())
design = 8 * n * (p + 1)
kinds = {k: dict(bytes=v[0], count=v[1], designs=v[0] / design, shapes=sorted(v[2])[:4])
         for k, v in sorted(by_site.items(), key=lambda kv: -kv[1][0])}
out = dict(model=model, n=n, p=p, opts=opts, peak=peak, records=records,
           reachable_before_fit=before, live_after=current - base,
           peak_designs=peak / design, records_designs=records / design,
           excess_designs=(peak - records) / design, records_by_site=kinds)
print(json.dumps(out))
