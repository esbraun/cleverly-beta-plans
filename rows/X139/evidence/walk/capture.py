"""Capture every node's (problem, initial state, walk kwargs, result) of a fit."""
import sys, pickle, warnings, time
import numpy as np
sys.path.insert(0, "/home/user/cleverly-tmle")
warnings.simplefilter("ignore")
from tests.unit._continuous_longitudinal_support import simulate_ct, CT_COLUMNS
import tests.unit.test_continuous_longitudinal as T
from cleverly.survival import _longitudinal_targeting as TG, ContinuousLongitudinalTMLE
import cleverly.survival.longitudinal as L

n = int(sys.argv[1]); arg = sys.argv[2] if len(sys.argv) > 2 else "disc"; cont = arg.startswith("cont"); ncont = int(arg[4:] or 1) if cont else 0
out = sys.argv[3] if len(sys.argv) > 3 else f"/tmp/claude-0/x139-walk/cap_{n}_{arg}.pkl"
rec = []
orig = TG.walk_node
def w(problem, initial, **kw):
    t0 = time.perf_counter()
    r = orig(problem, initial, **kw)
    rec.append(dict(problem=problem, initial=initial, kw=kw, steps=r.steps, halvings=r.halvings,
                    parts=r.parts, start=r.start, final=r.state, secs=time.perf_counter() - t0))
    return r
TG.walk_node = w
L.targeting.walk_node = w
fr = simulate_ct(n, 1)
cols = dict(CT_COLUMNS)
if cont:
    rng = np.random.default_rng(5)
    extra = []
    for j in range(ncont):
        z = rng.standard_normal(fr["id"].max() + 1)
        fr[f"Z{j}"] = z[fr["id"].to_numpy()]
        extra.append(f"Z{j}")
    cols["baseline"] = ["W1", "W2"] + extra
t0 = time.perf_counter()
ContinuousLongitudinalTMLE([10.0, 20.0], regimes=T.REGIMES, reference="never", cross_fit=False,
                           random_state=0, **T.COX).fit(fr, **cols)
print("fit secs", time.perf_counter() - t0)
walked = [r for r in rec if r["kw"].get("walk", True)]
print("nodes walked", len(walked), [(r["problem"].size, r["steps"], r["halvings"], round(r["secs"], 2)) for r in walked])
with open(out, "wb") as f:
    pickle.dump(rec, f)
