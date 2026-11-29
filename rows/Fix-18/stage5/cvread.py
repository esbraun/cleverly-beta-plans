"""Paired reading of the CV-penalized candidate probe against Stage 4's 4b and 4g (same draws)."""
import glob
import json
import sys
from pathlib import Path

import numpy as np

here = Path(__file__).resolve().parent
s4 = here.parent / "stage4"


def load(paths):
    out = {}
    for p in paths:
        for line in open(p):
            if line.strip():
                r = json.loads(line)
                out[r["replicate"]] = r
    return out


cv = load([here / "cv.jsonl"])
b = load([s4 / "4b.jsonl"])
g = load([s4 / "4g.jsonl"])
reps = sorted(set(cv) & set(b) & set(g))
k = "scale at 2"


def col(rows, f):
    return np.array([f(rows[r]) for r in reps])


def curve(r):
    x = r["contrasts"][k]
    return x["curve_var"] / x["var_d0"]


def remainder(r):
    x = r["contrasts"][k]
    return x["estimate"] - x["truth"] - x["pn_d0"]


print(f"draws {len(reps)}")
for name, rows in (("4b fixed ridge", b), ("cv candidate", cv), ("4g oracle", g)):
    c, l2 = col(rows, curve), col(rows, lambda r: r["ratio_l2"])
    print(f"{name:15s} median curve/var(D0) {np.median(c):.3f}  median ratio MSE {np.median(l2):.4f}")
d_cv, d_b = col(cv, curve) - col(g, curve), col(b, curve) - col(g, curve)
print(f"curve gap to oracle: 4b median {np.median(d_b):+.3f}, cv median {np.median(d_cv):+.3f}")
print(f"cv - 4b curve, paired: mean {np.mean(d_cv - d_b):+.4f} (SE {np.std(d_cv - d_b, ddof=1) / np.sqrt(len(reps)):.4f})")
wts = [r["weights"][-5:] for r in (cv[i] for i in reps)]
print("node-2 weight of the cv candidate: median", np.median([w[-1] for ws in wts for w in ws]),
      "min", np.min([w[-1] for ws in wts for w in ws]))
rb, rc, rg = col(b, remainder), col(cv, remainder), col(g, remainder)
v = np.mean([b[r]["contrasts"][k]["var_d0"] for r in reps]) / 2000
print(f"Var(R)/V: 4b {rb.var(ddof=1)/v:.3f}  cv {rc.var(ddof=1)/v:.3f}  oracle {rg.var(ddof=1)/v:.3f}  (on {len(reps)} draws, noisy)")
