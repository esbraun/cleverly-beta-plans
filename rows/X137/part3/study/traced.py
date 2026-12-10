"""X137 part 3: tracemalloc peak of one warm fit of an X165 route, in designs.

usage: traced.py ROUTE DATA_JSON OPTIONS_JSON N P   (PYTHONPATH=<worktree>/src)

Draws the harness's seeded data, fits once untraced (warm caches and imports), then fits again
under tracemalloc and prints one JSON line: the traced peak above the pre-fit baseline in bytes
and in the route's designs (``design_bytes``, 8 n (width + 1)), and the fit's wall seconds.
The fit's result is kept in a list and released before the traced fit, so no argument of the
traced call is held by this script beyond the call (the X139 wrapper lesson).
"""
import json
import sys
import time
import tracemalloc
import warnings

PLANS = "/home/user/cleverly-beta-plans"
sys.path.insert(0, f"{PLANS}/external-review/library-audit-2026-12-06")
sys.path.insert(0, f"{PLANS}/rows/X165/probes")

import x165_routes  # noqa: E402
from harness import data as hdata  # noqa: E402
from harness.learners import learner_set  # noqa: E402
from harness.routes import Context  # noqa: E402

route, data, opts, n, p = sys.argv[1], json.loads(sys.argv[2]), json.loads(sys.argv[3]), int(
    sys.argv[4]), int(sys.argv[5])
warnings.simplefilter("ignore")
data = dict(data)
family = data.pop("family", "longitudinal")
frame, truth = hdata.make(family, n=n, p=p, **data)
ctx = Context(frame=frame, truth=truth, learners=learner_set("L0"), options=opts)
work = getattr(x165_routes, route)(ctx)
held = [work.fit()]
held.clear()
tracemalloc.start()
base = tracemalloc.get_traced_memory()[0]
start = time.perf_counter()
held.append(work.fit())
seconds = time.perf_counter() - start
peak = tracemalloc.get_traced_memory()[1] - base
tracemalloc.stop()
print(json.dumps({"route": route, "n": n, "p": p, "family": family, "data": data, "options": opts,
                  "traced_peak_bytes": peak, "design_bytes": work.design_bytes,
                  "traced_peak_designs": peak / work.design_bytes, "traced_fit_seconds": seconds}))
