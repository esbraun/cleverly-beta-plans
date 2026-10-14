"""Review probe: how much kappa moves each ARM's SD (not only the ATE) on the kappa laws.

A study cell can see a term only when dropping it moves the SE ratio well outside the cell's
99% interval (about +/- 0.035 at 2,400 draws).  The plan reports the ATE effect only.
"""

from __future__ import annotations

import os
import sys

import numpy as np
from scipy.special import expit

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import x58_quad as Q  # noqa: E402


def arm_effect(tag, g0f, qf, **kw):
    W, A, Y, om = Q.grid(kw.pop("nodes", 30), g0f, qf)
    fit = Q.population(W, A, Y, om, **kw)
    full = Q.avar(fit)
    zk = Q.avar(fit, zero=("kappa",))
    zb = Q.avar(fit, zero=("beta",))
    kap = []
    for a in (0.0, 1.0):
        d = fit["arms"][a]
        v = d["qs"] * (1 - d["qs"])
        kap.append(np.sum(om * v * d["H"]) / np.sum(om * d["R"] * v * d["H"] ** 2))
    r = lambda z, k: np.sqrt(z[k] / full[k])
    print(f"{tag}: kappa=({kap[0]:.3f},{kap[1]:.3f})  kappa forced to 1 -> SE ratio "
          f"ey0 {r(zk, 'ey0'):.3f} ey1 {r(zk, 'ey1'):.3f} ate {r(zk, 'ate'):.3f};  "
          f"beta dropped -> ey0 {r(zb, 'ey0'):.3f} ey1 {r(zb, 'ey1'):.3f} ate {r(zb, 'ate'):.3f}",
          flush=True)


if __name__ == "__main__":
    gU = lambda W: expit(-1.2 + 1.2 * W[:, 0] ** 2 + 0.5 * W[:, 2])
    qU = lambda a, W: expit(-0.2 + 0.4 * a + (0.9 + 0.3 * a) * W[:, 0] + 0.4 * W[:, 1])
    arm_effect("W-b U-shaped, linear-logit G", gU, qU, degree=1)
    arm_effect("W-b U-shaped, cubic-logit G", gU, qU, degree=3)
    gB = lambda W: expit(2.5 * W[:, 0] + 0.8 * W[:, 2])
    qB = lambda a, W: expit(-0.2 + 0.5 * a + 1.5 * W[:, 0] + 0.5 * W[:, 1])
    arm_effect("W-c steep g, bounds (0.05,0.95)", gB, qB, bounds=(0.05, 0.95))
    arm_effect("W-c steep g, bounds (0.10,0.90)", gB, qB, bounds=(0.10, 0.90))
    arm_effect("binary_active, cubic G", None, None)
