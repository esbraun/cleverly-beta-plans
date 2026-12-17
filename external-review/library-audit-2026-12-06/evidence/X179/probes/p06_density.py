"""X179 p06: density and ratio_balance checks on a dose fit (P23, P24, P1).

X156's law (continuous A), MTP with one Shift, density route (ratio="density") and classifier
route. Reports which checks run by default, their flags, cost and peak memory.
Run: python -I p06_density.py n
"""

import os, sys, time, resource, warnings
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
warnings.simplefilter("ignore")
import _law as L
from cleverly import CausalStudy, ModifiedTreatmentPolicy as MTP
from cleverly.interventions import Shift
from cleverly.learners import GLM

n = int(sys.argv[1]) if len(sys.argv) > 1 else 1000
rss = lambda: resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024
s = CausalStudy(L.draw(n, 21), design=L.design())
for route in ("density", "classifier"):
    t0 = time.time()
    try:
        r = s.estimate(MTP([Shift(0.5, cap=None)]), **L.learners(), ratio=route, random_state=2)
    except Exception as e:
        print(f"[{route}] fit {type(e).__name__}: {str(e)[:300]}")
        continue
    print(f"[{route}] n={n} fit {time.time()-t0:.1f}s rss {rss():.0f} MB", flush=True)
    plan = r.diagnostics.learners(plan_only=True)
    print(f"[{route}] default checks: {[c.name for c in plan.checks]}")
    for check in ("density", "ratio_balance"):
        t0 = time.time()
        try:
            out = r.diagnostics.learners(checks=(check,), random_state=0)
            c = [c for c in out.checks if c.name == check][0]
            print(f"[{route}] {check}: {time.time()-t0:.1f}s status={c.status} flagged={c.flagged} "
                  f"rss {rss():.0f} MB | {c.reading[:300]}", flush=True)
        except Exception as e:
            print(f"[{route}] {check}: {type(e).__name__}: {str(e)[:300]}", flush=True)
