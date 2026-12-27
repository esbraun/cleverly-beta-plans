"""B1, B2 and N1 on the challenge's own laws, at each switch setting."""
import os, sys
from helpers import *

W = np.repeat([0, 1], 200); A = np.tile([0, 1], 200); F = W == A


def frame(e1, e2, c1=None, **k):
    y1 = e1.astype(int); y2 = (e1 | e2).astype(float)
    d = dict(W=W, A=A, Y1=y1.astype(float), Y2=y2, **k)
    if c1 is not None: d["C1"] = 1; d["C2"] = np.where(e1, 1, 1 - c1.astype(int)); d["Y2"] = np.where((d["C2"] == 0), np.nan, y2)
    return pd.DataFrame(d)


def go(tag, d, regs, ref, hz, cens=False, **kw):
    for m in ("off", "drop"):
        os.environ["X347"] = m
        fx = dict(censoring=["C1", "C2"]) if cens else {}
        if cens: kw["censoring_learner"] = Const()
        try: show(f"{tag} {m}", ltmle(regs, ref, hz, **kw).fit(d, outcome=["Y1", "Y2"], treatment="A", baseline=["W"], **fx))
        except Exception as x: print(tag, m, type(x).__name__, str(x)[:300])


f = np.flatnonzero(F); n = np.flatnonzero(~F)
# B1: 20 of 200 followers fail at visit 1, 140 are censored, 40 fail at visit 2
e1 = np.zeros(400, bool); c = e1.copy(); e2 = e1.copy(); g = np.random.default_rng(1).permutation(f)
e1[g[:20]] = 1; c[g[20:160]] = 1; e2[g[160:]] = 1; e1[n[::10]] = 1; e2[n[1::10]] = 1
for b in ({}, dict(node_bounds={2: (0.0, 0.8)})):
    go("B1" + str(b)[:20], frame(e1, e2, c), {"rule": rule}, "rule", [2], cens=True, **b)
# B2: 80% fail at visit 1, the rest at visit 2, visit 2 bounded by [0, .1]
e1[:] = 0; e2[:] = 0; e1[g[:160]] = 1; e2[g[160:]] = 1; e1[n[::10]] = 1; e2[n[1::10]] = 1
for al in ("iterative", "one_step"):
    for iso in (False, True):
        go(f"B2 {al[:4]} {iso}", frame(e1, e2), {"rule": rule}, "rule", [1, 2], node_bounds={2: (0.0, 0.1)}, targeting=al, isotonic=iso)
# N1: ratio of an empty rule against a control
e1[:] = 0; e2[:] = 0; e1[n[::5]] = 1
os.environ["X347"] = "drop"
r = ltmle({"rule": rule, "ctl": 0}, "ctl", [1]).fit(frame(e1, e2), outcome=["Y1", "Y2"], treatment="A", baseline=["W"])
show("N1", r)
for fn in ("ratio", "contrast"):
    try: print(fn, getattr(r, fn)("risk_regimen[rule @ t=1]", "risk_regimen[ctl @ t=1]"))
    except Exception as x: print(fn, type(x).__name__, str(x)[:200])
