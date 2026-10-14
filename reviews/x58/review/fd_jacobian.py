"""Review probe: the analytic Jacobian of x58_quad.py against a central finite difference.

The stacked population map  theta -> P U(theta)  is re-implemented here from the stage table
of the plan (section 2.1), independently of x58_quad.jacobian, and differenced in every
coordinate.  Laws:

* M1: binary_active, outcome design WITHOUT the intercept column ([A, W, A W]), so arm 0 has
  no free intercept and eps0* is material (the plan's W1 law);
* M2: binary_active, outcome without W1 (the plan's pseudo-true law);
* M3: the steep-g bound law W-c at g_bounds (0.05, 0.95), outcome without W1;
* M4: binary_active, correct outcome (eps* = 0).

Prints eps*, each block's largest |analytic - FD| relative to the block scale, and each
block's size (so a zero block is visible as zero rather than as agreement).
"""

from __future__ import annotations

import os
import sys

import numpy as np
from scipy.special import expit, logit

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import x58_quad as Q  # noqa: E402

ALPHA = Q.ALPHA


def make_design(intercept: bool):
    def design(a, w):
        a = np.asarray(a, float).reshape(-1, 1)
        cols = ([np.ones(len(w))] if intercept else []) + [a, w, a * w]
        return np.column_stack(cols)
    return design


def basis(q, degree):
    qc = np.clip(q, Q.CLIP, 1 - Q.CLIP)
    z = logit(qc)
    return np.column_stack([np.ones_like(z)] + [z**k for k in range(1, degree + 1)])


def PU(theta, W, A, Y, om, p, r, cols, bounds, design):
    """The population stacked map at an arbitrary theta (independent implementation)."""
    lo, hi = bounds
    Wo = W if cols is None else W[:, cols]
    beta = theta[:p]
    X = design(A, Wo)
    out = [X.T @ (om * (Y - expit(X @ beta)))]
    k = p
    psis = theta[-2:]
    qs_list = []
    for j, a in enumerate((0.0, 1.0)):
        gamma = theta[k:k + r]
        eps = theta[k + r]
        k += r + 1
        Xa = design(np.full(len(Y), a), Wo)
        q = expit(Xa @ beta)
        phi = basis(q, r - 1)
        R = (A == a).astype(float)
        G = expit(phi @ gamma)
        H = 1.0 / np.clip(G, lo, hi)
        qs = expit(logit(np.clip(q, 1 - ALPHA, ALPHA)) + eps * H)
        out.append(phi.T @ (om * (R - G)))
        out.append(np.array([np.sum(om * R * H * (Y - qs))]))
        qs_list.append(qs)
    for j in range(2):
        out.append(np.array([np.sum(om * qs_list[j]) - psis[j]]))
    return np.concatenate(out)


def run(tag, g0f=None, qf=None, cols=None, bounds=(0.01, 0.99), intercept=True, degree=3,
        nodes=30, h=1e-6):
    design = make_design(intercept)
    Q.design = design  # the quad module builds its fit and Jacobian on this design
    W, A, Y, om = Q.grid(nodes, g0f, qf)
    fit = Q.population(W, A, Y, om, degree=degree, bounds=bounds, cols=cols)
    J, U = Q.jacobian(fit)
    p = fit["X"].shape[1]
    r = degree + 1
    theta = np.concatenate([fit["beta"]] + [np.concatenate([fit["arms"][a]["gamma"],
                                                             [fit["arms"][a]["eps"]]])
                                            for a in (0.0, 1.0)]
                           + [[fit["arms"][0.0]["psi"], fit["arms"][1.0]["psi"]]])
    base = PU(theta, W, A, Y, om, p, r, cols, bounds, design)
    Jfd = np.zeros_like(J)
    for i in range(len(theta)):
        e = np.zeros_like(theta)
        e[i] = h * max(1.0, abs(theta[i]))
        Jfd[:, i] = (PU(theta + e, W, A, Y, om, p, r, cols, bounds, design)
                     - PU(theta - e, W, A, Y, om, p, r, cols, bounds, design)) / (2 * e[i])
    names = (["b"] * p + ["g0"] * r + ["e0"] + ["g1"] * r + ["e1"] + ["p0", "p1"])
    blocks = {}
    for i, ri in enumerate(names):
        for j, cj in enumerate(names):
            key = (ri, cj)
            blocks.setdefault(key, []).append((J[i, j], Jfd[i, j]))
    eps = (fit["arms"][0.0]["eps"], fit["arms"][1.0]["eps"])
    print(f"{tag}: |P U(theta*)| max {np.max(np.abs(base)):.1e}  eps*=({eps[0]:.3e},{eps[1]:.3e}) "
          f"clipped=({fit['arms'][0.0]['clipped']:.3f},{fit['arms'][1.0]['clipped']:.3f})")
    worst = 0.0
    for key in [("e0", "b"), ("e0", "g0"), ("p0", "g0"), ("p0", "b"), ("g0", "b"), ("e0", "e0"),
                ("p0", "e0"), ("e1", "b"), ("e1", "g1"), ("p1", "g1"), ("p1", "b"), ("g1", "b")]:
        a = np.array(blocks[key])
        size = np.max(np.abs(a[:, 1]))
        err = np.max(np.abs(a[:, 0] - a[:, 1]))
        rel = err / max(size, 1e-300)
        worst = max(worst, rel if size > 1e-8 else 0.0)
        print(f"   block d{key[0]}/d{key[1]}: size {size:.3e}  max|an-fd| {err:.2e}  rel {rel:.1e}")
    full = Q.avar(fit)
    for z in ("gamma", "beta_via_G", "kappa", "beta"):
        v = Q.avar(fit, zero=(z,))
        print(f"   zero {z:<10}: ate sd ratio {np.sqrt(v['ate'] / full['ate']):.4f}")
    print(f"   sqrt(n) sd ate {np.sqrt(full['ate']):.4f}  corr {full['cov'] / np.sqrt(full['ey0'] * full['ey1']):.3f}"
          f"  worst nonzero-block rel error {worst:.1e}", flush=True)


if __name__ == "__main__":
    run("M1 binary_active, no intercept in x", intercept=False)
    run("M2 binary_active, Q without W1", cols=[1, 2])
    gB = lambda W: expit(2.5 * W[:, 0] + 0.8 * W[:, 2])
    qB = lambda a, W: expit(-0.2 + 0.5 * a + 1.5 * W[:, 0] + 0.5 * W[:, 1])
    run("M3 steep g, bounds (0.05,0.95), Q without W1", gB, qB, cols=[1, 2], bounds=(0.05, 0.95))
    run("M4 binary_active, correct Q")
