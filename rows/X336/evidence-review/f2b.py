"""Finding 2: thin reference (units 0, 3), level V in four units, level Z in the rest; and mixed inputs."""
import numpy as np
from common import *  # noqa
def data(seed, dense_x=False):
    fr = units((), per=PER, seed=seed); rng = np.random.default_rng(seed + 50); p = fr["psu"]
    lev = np.where(np.isin(p, (0, 3)), 0, np.where(np.isin(p, (6, 9, 12, 15)), 1, 2))
    fr["V"] = (lev == 1).astype(float); fr["Z"] = (lev == 2).astype(float)
    fr["Y"] = 0.4 * fr["W"] + 0.3 * fr["X"] * fr["A"] + fr["A"] * (0.5 + 0.4 * fr["V"] - 0.2 * fr["Z"]) + rng.normal(size=len(fr))
    return fr
ratio = []
for seed in range(6):
    fr, rep = design(data(seed), "JK1")
    m = MSM.linear(modifiers=("V", "Z", "X"))
    for label, r, s in (("refit", rep, {"replicate_variance": "refit"}), ("jackknife", None, {"cluster_variance": "jackknife", "cross_fit": True, "n_folds": 2})):
        res = point(fr, r, msm=m, estimands=["msm"], **s)
        v, z, x = (next(k for k in res.estimates if k.endswith(t)) for t in (":V]", ":Z]", ":X]"))
        for lab, names, f in (("V-Z", [v, z], lambda t: t[0] - t[1]), ("-Z+V", [z, v], lambda t: t[1] - t[0])):
            try: print(seed, label, lab, describe(res.contrast(f, names)))
            except Exception as e: print(seed, label, lab, type(e).__name__, str(e)[:110])
        if seed < 2:
            print("     V", describe(res.estimates[v])); print("     Z", describe(res.estimates[z])); print("     X", describe(res.estimates[x]))
            for lab, names, f in (("(V-Z)+X", [v, z, x], lambda t: t[0]-t[1]+t[2]), ("X+(V-Z)", [x, v, z], lambda t: t[1]-t[2]+t[0])):
                try: print("    ", lab, describe(res.contrast(f, names)))
                except Exception as e: print("    ", lab, type(e).__name__, str(e)[:110])
