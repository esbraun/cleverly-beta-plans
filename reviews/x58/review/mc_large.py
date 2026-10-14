"""Review probe: a larger Monte Carlo of the hand-built stack on binary_active.

Reuses reviews/x58/x58_probe.py (fit_all, stacked_curves).  Seeds 5_000_000 + r, disjoint
from the plan's probe seeds (900_000 + r).  Reports the SE ratio with a bootstrap 99% interval,
coverage, and the MC versus reported cross-arm covariance.
"""

from __future__ import annotations

import os
import sys
from multiprocessing import Pool

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import x58_probe as P  # noqa: E402


def one(args):
    n, r, cols = args
    frame, _ = P.LAW.sample(n, 5_000_000 + r)
    try:
        fit = P.fit_all(frame, 3, outcome_cols=cols)
        curves, _, _ = P.stacked_curves(fit)
    except Exception as exc:  # separation, singular
        return None
    ate_if = curves[:, 1] - curves[:, 0]
    plug = [fit["arms"][a]["R"] * fit["arms"][a]["H"] * (fit["Y"] - fit["arms"][a]["qs"])
            + fit["arms"][a]["qs"] - fit["arms"][a]["psi"] for a in (0.0, 1.0)]
    se = lambda c: float(np.sqrt(np.var(c, ddof=1) / n))
    p0, p1 = fit["arms"][0.0]["psi"], fit["arms"][1.0]["psi"]
    return (p1 - p0, p0, p1, se(ate_if), se(curves[:, 0]), se(curves[:, 1]),
            float(np.cov(curves[:, 0], curves[:, 1])[0, 1] / n), se(plug[1] - plug[0]))


def ratio_ci(est, se, rng, B=2000):
    R = len(est)
    vals = []
    for _ in range(B):
        i = rng.integers(0, R, R)
        vals.append(se[i].mean() / est[i].std(ddof=1))
    return np.quantile(vals, [0.005, 0.995])


def main(n, reps, cols=None):
    truth = P.LAW.truth()
    with Pool(4) as pool:
        out = [o for o in pool.map(one, [(n, r, cols) for r in range(reps)], chunksize=20) if o]
    a = np.array(out)
    rng = np.random.default_rng(1)
    print(f"n={n} reps={len(a)} (failed {reps - len(a)}) cols={cols}")
    for k, name, j in (("ate", "ate", 0), ("ey0", "ey0", 1), ("ey1", "ey1", 2)):
        sej = {0: 3, 1: 4, 2: 5}[j]
        ratio = a[:, sej].mean() / a[:, j].std(ddof=1)
        lo, hi = ratio_ci(a[:, j], a[:, sej], rng)
        t = truth[k]
        cover = np.mean(np.abs(a[:, j] - t) <= 1.959964 * a[:, sej])
        print(f"  {name}: sqrt(n)*MC sd {a[:, j].std(ddof=1) * np.sqrt(n):.4f} "
              f"sqrt(n)*mean se {a[:, sej].mean() * np.sqrt(n):.4f} ratio {ratio:.4f} "
              f"99% [{lo:.4f},{hi:.4f}] cover {cover:.4f} bias {a[:, j].mean() - t:+.5f}")
    emp = np.cov(a[:, 1], a[:, 2])[0, 1]
    print(f"  MC corr(ey0,ey1) {emp / np.sqrt(a[:, 1].var(ddof=1) * a[:, 2].var(ddof=1)):.4f} "
          f"reported mean corr {a[:, 6].mean() / np.sqrt((a[:, 4]**2).mean() * (a[:, 5]**2).mean()):.4f}")
    print(f"  plugin ate ratio {a[:, 7].mean() / a[:, 0].std(ddof=1):.4f}", flush=True)


if __name__ == "__main__":
    for n, reps in ((500, 4000), (1500, 4000), (6000, 4000)):
        main(n, reps)
