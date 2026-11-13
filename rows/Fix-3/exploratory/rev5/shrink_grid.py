"""Rev 5 exploratory, DIAGNOSIS laws only: how strongly must the acceleration be shrunk before the
Cornish-Fisher shift stops hurting the symmetric law, and what is left of the gain on skewed laws.

a_k = a max(0, 1 - k var_hat(a) / a^2) (k = 1 is candidates.py's ES), and the hard threshold
a 1{|a| > 2 sd_hat(a)}.  WO0/WO1: widen-only (each endpoint moves outward by its Cornish-Fisher
shift and never inward), with the raw and the k = 1 acceleration; w = mean width over T's.  Reference t at max(nu, 5).  Coverage (below/above), withheld as misses.
Usage: python shrink_grid.py <dir with p_*.csv>   [derivation: the shrinkage family is ours]
"""
import sys, glob
import numpy as np, pandas as pd
from scipy import stats

D = sys.argv[1]; z = stats.norm.ppf(.975); K = 2 * z * z + 1
for path in sorted(glob.glob(f"{D}/p_*.csv")):
    cols = list(pd.read_csv(path, nrows=0).columns)
    cols = cols if "err" in cols else cols + ["err"]
    d = pd.read_csv(path, skiprows=1, names=cols); d = d[d.psi.notna() & d.err.isna()]
    label = d.label.iloc[0]
    if label not in ("ho_hurdle", "lognormal06", "student", "lognormal"):
        continue
    for nm, g in d.groupby("estimand"):
        psi, se, t, a, av, nu = (g[c].to_numpy(float) for c in ("psi", "se", "truth", "a_hat", "a_var", "nu"))
        tq = stats.t.ppf(.975, np.maximum(np.nan_to_num(nu, nan=1e9), 5))
        out = []
        for name, ak in [("k0", a)] + [(f"k{k}", a * np.maximum(0, 1 - k * av / np.maximum(a * a, 1e-300))) for k in (1, 2, 4, 8)] + [("hard2", a * (np.abs(a) > 2 * np.sqrt(av))), ("none", 0 * a)]:
            lo, hi = psi - se * (tq - ak * K), psi + se * (tq + ak * K)
            out.append(f"{name} {np.mean((lo <= t) & (t <= hi)):.4f}({np.mean(hi < t):.3f}/{np.mean(lo > t):.3f})")
        for name, ak in (("WO0", a), ("WO1", a * np.maximum(0, 1 - av / np.maximum(a * a, 1e-300)))):
            # widen-only: each side moves out by the shift it would get, never in   [derivation]
            lo, hi = psi - se * np.maximum(tq, tq - ak * K), psi + se * np.maximum(tq, tq + ak * K)
            w = np.mean(hi - lo) / np.mean(2 * tq * se)
            out.append(f"{name} {np.mean((lo <= t) & (t <= hi)):.4f}({np.mean(hi < t):.3f}/{np.mean(lo > t):.3f}) w{w:.3f}")
        print(f"{label:12s} {nm:11s} " + "  ".join(out))
