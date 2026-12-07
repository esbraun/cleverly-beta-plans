"""X178 probe 11: n ladder of the no-flag checks (plan section 4: growth of library code with n).

Harness point law (p = 100, binary), L0 learners, cross-fitted TMLE; each check timed cold (cache
cleared), warm median of 3. Fits are not timed here. Run from the audit folder with PYTHONPATH=.
"""
import json, sys, time, warnings; warnings.simplefilter("ignore")
import numpy as np
from harness import data, learners, routes

OPS = {"nuisance_models": lambda r: r.diagnostics.nuisance_models(), "validate": lambda r: r.validate(),
       "assess": lambda r: r.assess(), "support": lambda r: r.diagnostics.support()}
rows = []
for n in (10_000, 30_000, 100_000, 300_000):
    frame, truth = data.make("point", n=n, p=100, outcome="binary", seed=0)
    ctx = routes.Context(frame=frame, truth=truth, learners=learners.learner_set("L0", instrumented=False))
    r = routes.point_tmle(ctx).fit()
    rec = {"n": n}
    for name, op in OPS.items():
        times = []
        for _ in range(3):
            r.assessment_cache.clear(); t = time.perf_counter(); op(r); times.append(time.perf_counter() - t)
        rec[name] = float(np.median(times))
    rows.append(rec); print(json.dumps(rec), flush=True)
for name in OPS:
    ns = np.log([x["n"] for x in rows]); ts = np.log([x[name] for x in rows])
    print(name, "local slopes", [round(float((ts[i+1]-ts[i])/(ns[i+1]-ns[i])), 2) for i in range(len(ns)-1)])
