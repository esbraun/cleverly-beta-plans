"""Review probe: Gauss-Hermite convergence (30 vs 40 vs 50 nodes) on a smooth and a kinked law."""
import os, sys
import numpy as np
from scipy.special import expit
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import x58_quad as Q

def sds(nodes, g0f=None, qf=None, **kw):
    W, A, Y, om = Q.grid(nodes, g0f, qf)
    fit = Q.population(W, A, Y, om, **kw)
    v = Q.avar(fit)
    return np.array([np.sqrt(v["ey0"]), np.sqrt(v["ey1"]), np.sqrt(v["ate"]), fit["arms"][0.0]["psi"], fit["arms"][1.0]["psi"]])

gB = lambda W: expit(2.5 * W[:, 0] + 0.8 * W[:, 2])
qB = lambda a, W: expit(-0.2 + 0.5 * a + 1.5 * W[:, 0] + 0.5 * W[:, 1])
for tag, kw in (("binary_active", {}), ("W-c bounds (0.05,0.95)", dict(g0f=gB, qf=qB, bounds=(0.05, 0.95)))):
    r = {k: sds(k, **kw) for k in (30, 40, 50)}
    print(tag, "rel change 30->40", np.max(np.abs(r[40] / r[30] - 1)), "40->50", np.max(np.abs(r[50] / r[40] - 1)), flush=True)
