"""X157 D1-D4: Incremental declaration refusals and names."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from _common import *

def tryit(label, fn):
    try:
        v = fn(); print(f"OK      {label}: {v!r}")
    except Exception as x:
        print(f"RAISES  {label}: {type(x).__name__}: {str(x)[:160]}")

for d in (0, -1, float("nan"), float("inf"), "2", None, True, np.float32(2.0), np.int64(3), 1e-300, 1e300):
    tryit(f"Incremental({d!r})", lambda d=d: Incremental(d).name)
for m in ({}, [], {"a": 2.0, "a ": 1}, [("a", 2.0), ("a", 3.0)], {1: 2.0, 1.0: 3.0}, {"a": 0}, [("a",)], {True: 2.0}):
    tryit(f"Incremental({m!r})", lambda m=m: Incremental(m).name)
tryit("names 2 vs 2.0000001", lambda: (Incremental(2.0).name, Incremental(2.0000001).name))
tryit("name natural", lambda: (Incremental(1.0).name, Incremental({"x": 1.0}).name))
tryit("factors scalar on 3 levels", lambda: Incremental(2.0).factors((0, 1, 2)))
tryit("factors scalar on 1 level", lambda: Incremental(2.0).factors((0,)))
tryit("factors unknown key", lambda: Incremental({"z": 2.0}).factors(("a", "b")))
tryit("factors {True:2} on (0,1)", lambda: Incremental({True: 2.0}).factors((0, 1)).tolist())
tryit("factors {1:2} on ('0','1')", lambda: Incremental({1: 2.0}).factors(("0", "1")).tolist())

# fit-level: scalar on 3 arms must refuse before any learner; key not a level
f3, _, _ = point_law(600, arms=3, outcome="continuous")
class Boom(LogisticRegression):
    def fit(self, *a, **k):
        raise RuntimeError("learner called")
tryit("fit scalar on 3 arms (before learner?)", lambda: fit(f3, [Incremental(1.0), Incremental(2.0)], outcome_learner=LinearRegression(), treatment_learner=Boom()).estimates)
tryit("fit unknown key on 3 arms", lambda: fit(f3, [Incremental({1: 1.0}, name="a"), Incremental({9: 2.0})], outcome_learner=LinearRegression(), treatment_learner=Boom()).estimates)
# one arm only in data
f1, _, _ = point_law(600)
f1["A"] = 1
tryit("fit constant treatment", lambda: fit(f1, [Incremental(1.0), Incremental(2.0)]).estimates)
# duplicated names
tryit("fit duplicate names", lambda: fit(f1, [Incremental(2.0), Incremental(2.0)]).estimates)
# continuous treatment
fc, _, _ = point_law(600)
fc["A"] = fc["A"] + np.random.default_rng(0).normal(size=len(fc))
tryit("fit continuous treatment", lambda: fit(fc, [Incremental(1.0), Incremental(2.0)]).estimates)

fb, g, Q = point_law(2000)
tryit("fit duplicate names (2 and 2.0000001)", lambda: fit(fb, [Incremental(2.0), Incremental(2.0000001)]).estimates)
for d in (1e-8, 1e-3, 1e3, 1e8, 1e300, 1e-300):
    def run(d=d):
        r = fit(fb, [Incremental(1.0), Incremental(d, name="d")])
        psi, se = est(r)["ey_ipsi[d]"]
        lim = truth(g, Q, (1.0, d))
        return f"psi={psi:.5f} se={se:.5f} truth={lim:.5f} label={r.estimates['ey_ipsi[d]'].support.label if hasattr(r.estimates['ey_ipsi[d]'].support,'label') else r.estimates['ey_ipsi[d]'].support}"
    tryit(f"fit delta={d:g}", run)
