"""X170: the walk's price at R0 and the warning, from the plan alone (no fit)."""
import sys, warnings, json, time
sys.path.insert(0, "/home/user/cleverly-beta-plans/external-review/library-audit-2026-12-06")
sys.path.insert(0, "/home/user/cleverly-beta-plans/rows/X170/probes/scale")
from harness import data
from harness.routes import Context
import x170_route
from sklearn.linear_model import LogisticRegression
from cleverly.survival import ContinuousSurvivalTMLE
from cleverly import _cost_check

n, p = int(sys.argv[1]), int(sys.argv[2])
frame, truth = data.make("point", n=n, p=p, outcome="binary", categorical="codes", seed=0)
ctx = Context(frame=frame, truth=truth, learners={"treatment": LogisticRegression()}, options={"treatment": "cell"})
f, base = x170_route.frame_for(ctx)
est = ContinuousSurvivalTMLE((0.5, 1.0, 2.0), random_state=0, treatment_learner=LogisticRegression())
t = time.time()
rec = est._planned_fits(f, time="time", event="event", treatment="A", baseline=base)
plan_s = time.time() - t
out = {"n": n, "p": p, "plan_s": round(plan_s, 2), "serial_wall_hours": rec.serial_wall_hours,
       "work": [(w.name, w.core_seconds, w.why) for w in rec.serial_work]}
class Stop(Exception): pass
def stop(*a, **k): raise Stop
est._initial = stop
with warnings.catch_warnings(record=True) as caught:
    warnings.simplefilter("always")
    try:
        est.fit(f, time="time", event="event", treatment="A", baseline=base)
    except Stop:
        pass
out["warnings"] = [f"{w.category.__name__}: {w.message}" for w in caught if "Cost" in w.category.__name__]
print(json.dumps(out, indent=1))
