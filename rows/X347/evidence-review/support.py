"""B4: nodes whose only followers have weight 0. M1: bounded first node with a covariate after baseline."""
import os, sys
from helpers import *
from sklearn.linear_model import LinearRegression

W = np.repeat([0, 1], 200); A = np.tile([0, 1], 200); F = W == A
f = np.random.default_rng(1).permutation(np.flatnonzero(F)); n = np.flatnonzero(~F)


def go(tag, d, regs, ref, hz, modes=("off", "drop", "iter"), fx=None, **kw):
    for m in modes:
        os.environ["X347"] = "off" if m == "iter" else m
        k = dict(kw)
        if m == "iter": k.pop("node_bounds", None); k.update(survival_model="iterated_mean", targeting=None, pseudo_learner=LinearRegression()); k = {a: b for a, b in k.items() if b is not None}
        try:
            o = ltmle(regs, ref, hz, **k)
            show(f"{tag} {m}", o.fit(d, outcome=["Y1", "Y2"], treatment="A", baseline=["W"], **(fx or {})))
        except Exception as x: print(tag, m, type(x).__name__, str(x)[:260])


def weighted(later_event, static=False):
    y1 = np.zeros(400); y1[n[::5]] = 1; y2 = y1.copy(); c2 = np.ones(400, int); wt = np.ones(400)
    zero = f[:20]; wt[zero] = 0; c2[f[20:]] = 0                      # positive-weight followers censored before visit 2
    if later_event: y2[zero[:10]] = 1
    y2[n[1::5]] = 1; y2[c2 == 0] = np.nan
    return pd.DataFrame(dict(W=W, A=A, wt=wt, C1=1, C2=c2, Y1=y1, Y2=y2))


fx = dict(weights="wt", censoring=["C1", "C2"])
if "b4" in sys.argv:
    for al in ("iterative", "one_step"):
        go(f"B4 {al[:4]}", weighted(False), {"rule": rule, "ctl": 0}, "ctl", [1, 2], fx=fx, censoring_learner=Const(), targeting=al)
    go("B4 bound", weighted(False), {"rule": rule, "ctl": 0}, "ctl", [1, 2], fx=fx, censoring_learner=Const(), node_bounds={2: (.2, .9)}, modes=("off", "drop"))
    go("B4 event", weighted(True), {"rule": rule, "ctl": 0}, "ctl", [1, 2], fx=fx, censoring_learner=Const())
    # the same with a static arm: arm 1 has no positive-weight row at visit 2
    d = weighted(False); arm = np.flatnonzero(A == 1); d["wt"] = 1.; d["C2"] = 1; d["Y1"] = 0.; d.loc[::7, "Y1"] = 1.; d["Y2"] = d.Y1; d.loc[3::11, "Y2"] = 1.
    d.loc[arm[:20], "wt"] = 0.; late = arm[20:]; late = late[d.Y1.values[late] == 0]; d.loc[late, "C2"] = 0; d.loc[late, "Y2"] = np.nan
    go("B4 static", d, {"trt": 1, "ctl": 0}, "ctl", [1, 2], fx=fx, censoring_learner=Const())
    d = weighted(False); d["wt"] = np.where(F, 0., 1.); d["C2"] = 1; d["Y2"] = d.Y2.fillna(0)
    for r in ({"rule": rule, "ctl": 0}, {"rule": rule}):
        go("B4 all weight 0 " + "+".join(r), d, r, list(r)[-1], [1, 2], fx=fx, censoring_learner=Const())
if "m1" in sys.argv:
    g = np.random.default_rng(0); L = (g.random(400) < .5).astype(float)
    y1 = np.zeros(400); y1[n[::5]] = 1; y2 = y1.copy(); y2[f[:30]] = 1; y2[n[1::5]] = 1
    d = pd.DataFrame(dict(W=W, A=A, L=np.where(y1 == 1, np.nan, L), Y1=y1, Y2=y2))
    go("M1", d, {"rule": rule, "ctl": 0}, "ctl", [1, 2], modes=("off", "drop"), fx=dict(time_varying=[[], ["L"]]), pseudo_learner=LinearRegression(), node_bounds={1: (.01, .5)}, targeting="one_step")
