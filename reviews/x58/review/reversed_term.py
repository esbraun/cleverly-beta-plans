"""Review probe: can an SD-level witness (W2) see a REVERSED generated-design term?

Var(D - T) = Var(D) - 2 Cov(D, T) + Var(T) against Var(D + T).  When Cov(D, T) is near zero, a
reversed sign leaves the SD unchanged and only a row-wise or covariance check catches it.
T is the stacked ATE curve minus the shipped (plug-in) ATE curve, at the law (quadrature).
"""

from __future__ import annotations

import os
import sys

import numpy as np
from scipy.special import expit

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import x58_quad as Q  # noqa: E402


def check(tag, g0f=None, qf=None, **kw):
    W, A, Y, om = Q.grid(30, g0f, qf)
    fit = Q.population(W, A, Y, om, **kw)
    J, U = Q.jacobian(fit)
    IF = -np.linalg.solve(J, U.T).T
    full = IF[:, -1] - IF[:, -2]
    plug = []
    for a in (0.0, 1.0):
        d = fit["arms"][a]
        plug.append(d["R"] * d["H"] * (fit["Y"] - d["qs"]) + d["qs"] - d["psi"])
    D = plug[1] - plug[0]
    T = full - D
    var = lambda z: float(np.sum(om * z * z))
    cov = float(np.sum(om * D * T))
    print(f"{tag}: sd full {np.sqrt(var(full)):.4f}  shipped {np.sqrt(var(D)):.4f}  "
          f"reversed {np.sqrt(var(D - T)):.4f} (ratio {np.sqrt(var(D - T) / var(full)):.3f})  "
          f"corr(D,T) {cov / np.sqrt(var(D) * var(T)):+.3f}", flush=True)


if __name__ == "__main__":
    check("binary_active, correct Q")
    gU = lambda W: expit(-1.2 + 1.2 * W[:, 0] ** 2 + 0.5 * W[:, 2])
    qU = lambda a, W: expit(-0.2 + 0.4 * a + (0.9 + 0.3 * a) * W[:, 0] + 0.4 * W[:, 1])
    check("W-b U-shaped, cubic G", gU, qU)
