"""Review probe: can witness W1 see the g_bounds mask in the Jacobian?

Mutation: drop the clip indicator m (treat H = 1 / G as unclipped in every derivative).  The
largest change it makes to any Jacobian entry is compared with the finite-difference noise
(about 1e-10).  Laws:

* L1: the plan's W1 law (binary_active, no intercept column in x): g_bounds never binds;
* L2: steep g (W-c), bounds (0.05, 0.95), CORRECT outcome: the bound binds, eps* = 0;
* L3: steep g, bounds (0.05, 0.95), outcome with no intercept column: the bound binds and
  eps* != 0.
"""

from __future__ import annotations

import os
import sys

import numpy as np
from scipy.special import expit

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
import fd_jacobian as F  # noqa: E402
import x58_quad as Q  # noqa: E402


def mask_effect(tag, g0f=None, qf=None, bounds=(0.01, 0.99), intercept=True, cols=None):
    Q.design = F.make_design(intercept)
    W, A, Y, om = Q.grid(30, g0f, qf)
    fit = Q.population(W, A, Y, om, bounds=bounds, cols=cols)
    J, _ = Q.jacobian(fit)
    v = Q.avar(fit)
    for a in (0.0, 1.0):
        fit["arms"][a]["m"] = np.ones_like(fit["arms"][a]["m"])
    Jm, _ = Q.jacobian(fit)
    vm = Q.avar(fit)
    eps = (fit["arms"][0.0]["eps"], fit["arms"][1.0]["eps"])
    clipped = (fit["arms"][0.0]["clipped"], fit["arms"][1.0]["clipped"])
    print(f"{tag}: eps*=({eps[0]:.2e},{eps[1]:.2e}) clipped=({clipped[0]:.3f},{clipped[1]:.3f}) "
          f"max|J - J_mask_dropped| {np.max(np.abs(J - Jm)):.2e}  ATE SD ratio mutant/full "
          f"{np.sqrt(vm['ate'] / v['ate']):.5f}", flush=True)


if __name__ == "__main__":
    gB = lambda W: expit(2.5 * W[:, 0] + 0.8 * W[:, 2])
    qB = lambda a, W: expit(-0.2 + 0.5 * a + 1.5 * W[:, 0] + 0.5 * W[:, 1])
    mask_effect("L1 plan W1 law (binary_active, no intercept)", intercept=False)
    mask_effect("L2 steep g, bounds (0.05,0.95), correct Q", gB, qB, bounds=(0.05, 0.95))
    mask_effect("L3 steep g, bounds (0.05,0.95), no intercept", gB, qB, bounds=(0.05, 0.95),
                intercept=False)
    # and the FD agreement of the unmutated Jacobian on L3
    F.run("L3 FD check", gB, qB, bounds=(0.05, 0.95), intercept=False)
