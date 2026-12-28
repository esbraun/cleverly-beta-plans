"""Finding 1. A full node with survivors of weight 0: rows kept, rows removed, control-only fit."""
from support import *
def law(static=False, flip=False):
    y1 = np.zeros(400); y1[n[::5]] = 1; y2 = y1.copy(); y2[n[1::5]] = 1; y2[n[2::9]] = 1; wt = np.ones(400)
    y1[f] = 1; y2[f] = 1; y1[f[:20]] = 0; y2[f[:20]] = float(flip); wt[f[:20]] = 0
    a = np.where(F, 1, 0) if static else A          # static: the followers are arm 1
    return pd.DataFrame(dict(W=W, A=a, wt=wt, Y1=y1, Y2=y2))
def run(tag, d, regs, hz, model, **kw):
    o = dict(kw)
    if model == "iter": o.update(survival_model="iterated_mean", targeting=None, pseudo_learner=LinearRegression())
    else: o.update(targeting=model)
    try:
        r = ltmle(regs, "ctl", hz, **o).fit(d, outcome=["Y1", "Y2"], treatment="A", baseline=["W"], weights="wt")
        for k, v in table(r).items():
            if " vs " not in k and "[" in k: print(f"  {tag:34s} {k:28s} {v[0]:.6f} se {v[1]:.5f} ci {v[2]} {v[3]}")
    except Exception as x: print(f"  {tag:34s} {type(x).__name__}: {str(x)[:420]}")
for name, arm, st in (("rule", rule, False), ("static", 1, True)):
    for model in ("iterative", "one_step", "iter"):
        print("##", name, model)
        d = law(st); gone = d[d.wt > 0].reset_index(drop=True); two = {name: arm, "ctl": 0}
        run("kept h=1,2", d, two, [1, 2], model); run("kept, zero rows fail at 2", law(st, True), two, [1, 2], model)
        run("removed h=1,2", gone, two, [1, 2], model); run("removed h=1", gone, two, [1], model); run("kept h=1", d, two, [1], model)
        run("control only kept", d, {"ctl": 0}, [1, 2], model); run("control only removed", gone, {"ctl": 0}, [1, 2], model)
