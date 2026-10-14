"""Review probe: is the stacked SE calibrated for psi* under a misspecified outcome model?

Two misspecified fits of binary_active, hand-built stack (x58_probe), seeds 7_000_000 + r:

* P1: the plan's pseudo-true cell, outcome without W1 (eps* ~ 1e-5);
* P2: the outcome design with no intercept column ([A, W, A W]); eps0* = -0.10, so the gamma
  and beta-through-G blocks are nonzero.

psi* comes from the quadrature module (x58_quad) with the same design, 40 nodes.
"""

from __future__ import annotations

import os
import sys
from multiprocessing import Pool

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
import fd_jacobian as F  # noqa: E402
import x58_probe as P  # noqa: E402
import x58_quad as Q  # noqa: E402

CASES = {"P1": dict(cols=[1, 2], intercept=True), "P2": dict(cols=None, intercept=False)}


def one(args):
    case, n, r = args
    spec = CASES[case]
    P.design = F.make_design(spec["intercept"])
    frame, _ = P.LAW.sample(n, 7_000_000 + r)
    fit = P.fit_all(frame, 3, outcome_cols=spec["cols"])
    curves, _, _ = P.stacked_curves(fit)
    se = lambda c: float(np.sqrt(np.var(c, ddof=1) / n))
    p0, p1 = fit["arms"][0.0]["psi"], fit["arms"][1.0]["psi"]
    return (p0, p1, p1 - p0, se(curves[:, 0]), se(curves[:, 1]), se(curves[:, 1] - curves[:, 0]))


def pseudo_truth(case):
    spec = CASES[case]
    Q.design = F.make_design(spec["intercept"])
    W, A, Y, om = Q.grid(40)
    fit = Q.population(W, A, Y, om, cols=spec["cols"])
    p0, p1 = fit["arms"][0.0]["psi"], fit["arms"][1.0]["psi"]
    return np.array([p0, p1, p1 - p0]), (fit["arms"][0.0]["eps"], fit["arms"][1.0]["eps"])


def main(case, n, reps):
    star, eps = pseudo_truth(case)
    psi0 = P.LAW.truth()
    zero = np.array([psi0["ey0"], psi0["ey1"], psi0["ate"]])
    with Pool(4) as pool:
        a = np.array(pool.map(one, [(case, n, r) for r in range(reps)], chunksize=25))
    print(f"{case} n={n} reps={reps} eps*=({eps[0]:.3e},{eps[1]:.3e}) psi*={np.round(star, 5)} "
          f"psi0={np.round(zero, 5)}")
    for j, name in enumerate(("ey0", "ey1", "ate")):
        est, se = a[:, j], a[:, 3 + j]
        ratio = se.mean() / est.std(ddof=1)
        c_star = np.mean(np.abs(est - star[j]) <= 1.959964 * se)
        c_zero = np.mean(np.abs(est - zero[j]) <= 1.959964 * se)
        print(f"  {name}: SE ratio {ratio:.4f} (MC SE of ratio ~{1 / np.sqrt(2 * reps):.3f})  "
              f"cover psi* {c_star:.4f}  cover psi0 {c_zero:.4f}  bias vs psi* {est.mean() - star[j]:+.5f}",
              flush=True)


if __name__ == "__main__":
    main("P1", 1500, 3000)
    main("P2", 1500, 3000)
