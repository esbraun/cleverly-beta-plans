"""Finding 2: three levels, a thin reference in ``thin`` units; the contrast of the dense two."""
import sys
import numpy as np, pandas as pd
from common import *  # noqa
from common import _jk1
thin = tuple(int(x) for x in sys.argv[1].split(",")) if len(sys.argv) > 1 else (0, 3)
kind = sys.argv[2] if len(sys.argv) > 2 else "JK1"

def data(seed=0, per=20):
    fr = units((), per=per, seed=seed)
    rng = np.random.default_rng(seed + 50)
    lev = np.where(np.isin(fr["psu"], thin), 0, 1 + rng.integers(0, 2, len(fr)))
    fr["V"] = (lev == 1).astype(float); fr["Z"] = (lev == 2).astype(float)
    fr["X"] = 0.0 * fr["X"] + rng.uniform(-1, 1, len(fr))
    fr["Y"] = 0.4 * fr["W"] + fr["A"] * (0.5 + 0.4 * fr["V"] - 0.2 * fr["Z"]) + rng.normal(size=len(fr))
    return fr
fr, rep = design(data(), kind)
settings = {
  "linearized": (rep, {}), "refit": (rep, {"replicate_variance": "refit"}),
  "clustered": (None, {}), "jackknife": (None, {"cluster_variance": "jackknife", "cross_fit": True, "n_folds": 2}),
  "clustered, folds": (None, {"cross_fit": True, "n_folds": 2}),
}
for name, (r, s) in settings.items():
    res = point(fr, r, msm=MSM.linear(modifiers=("V", "Z")), estimands=["msm"], **s)
    ks = [k for k in res.estimates if "[" in k]
    print("==", name)
    for k in ks: print("  ", k[-14:], describe(res.estimates[k]))
    v, z, o = (next(k for k in ks if k.endswith(t)) for t in (":V]", ":Z]", "[a]"))
    for label, names, f in (("V-Z", [v, z], lambda t: t[0]-t[1]), ("Z-V", [z, v], lambda t: t[0]-t[1]),
                     ("lvl V", [o, v], lambda t: t[0]+t[1]), ("V lvl", [v, o], lambda t: t[0]+t[1]), ("V+Z", [v, z], lambda t: t[0]+t[1])):
        try:
            c = res.contrast(f, names); print("  ", label, describe(c), "| route", getattr(c.replicate, "route", None), c.jackknife is not None)
        except Exception as x: print("  ", label, type(x).__name__, str(x)[:160])
    e = res.estimates[v]
    if e.replicate is not None and e.replicate.covariance is not None: print("   stored", e.replicate.covariance.names)
    held = [x for x in res.estimates.values() if x.replicate is not None and x.replicate.covariance is not None]
    if held: print("   stored", [n[-12:] for n in held[0].replicate.covariance.names])
    if e.jackknife is not None: print("   jk", e.jackknife.covariance.names)
    # The variance of the contrast from the values refitted here.
    if name in ("refit", "jackknife"):
        ys = []
        for j in range(40):
            if name == "refit":
                sub = fr.copy(); sub["wt"] = sub[f"r{j}"]; sub = sub[sub["wt"] > 0]
            else:
                sub = fr[fr["psu"] != j].copy()
            q = point(sub, None, msm=MSM.linear(modifiers=("V", "Z")), estimands=["msm"], **{k: w for k, w in s.items() if k != "replicate_variance" and k != "cluster_variance"})
            ys.append(q.estimates[v].psi - q.estimates[z].psi)
        ys = np.array(ys); centre = ys.mean()
        print("   by hand: se of V-Z over the refits", round(float(np.sqrt(39 / 40 * np.sum((ys - centre) ** 2))), 5))
    try:
        t = res.heterogeneity_test(); print("   het", t.statistic, t.p_value, t.reference)
    except Exception as x: 0 and print("   het", type(x).__name__, str(x)[:120])
