"""Review probe: laws on which the cross-arm covariance is material.

For each candidate law, the quadrature stack (x58_quad) gives the asymptotic arm SDs, their
correlation, and the ATE SD ratio of a curve that drops the cross-arm covariance
(sqrt((v0 + v1) / (v0 + v1 - 2 c))).  A joint cell can see a dropped cross term only when that
ratio is far from 1.  Also reports the shipped (plug-in) ATE ratio, so the law still shows the
generated-design deficit.
"""

from __future__ import annotations

import os
import sys

import numpy as np
from scipy.special import expit

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import x58_quad as Q  # noqa: E402


def summary(tag, g0f, qf, cols=None, **kw):
    W, A, Y, om = Q.grid(kw.pop("nodes", 30), g0f, qf)
    fit = Q.population(W, A, Y, om, cols=cols, **kw)
    v = Q.avar(fit)
    corr = v["cov"] / np.sqrt(v["ey0"] * v["ey1"])
    drop = np.sqrt((v["ey0"] + v["ey1"]) / v["ate"])
    plug = np.sqrt(Q.plugin_avar(fit) / v["ate"])
    nob = Q.avar(fit, zero=("beta",))
    print(f"{tag}: corr {corr:+.3f}  ATE ratio if cross term dropped {drop:.3f}  "
          f"shipped/plug-in ATE ratio {plug:.3f}  no-beta ratio {np.sqrt(nob['ate'] / v['ate']):.3f}  "
          f"sqrt(n) sd ate {np.sqrt(v['ate']):.3f}  psi=({fit['arms'][0.0]['psi']:.3f},{fit['arms'][1.0]['psi']:.3f})",
          flush=True)


if __name__ == "__main__":
    g_ba = lambda W: expit(0.5 * W[:, 0] + 1.6 * W[:, 2])
    for s in (1.5, 2.5, 3.5):
        q = lambda a, W, s=s: expit(np.where(a == 1, 0.3, -0.3) + s * W[:, 0] + 0.8 * W[:, 1])
        summary(f"shared index, slope {s} on W1", g_ba, q)
    for s in (1.5, 2.5):
        q = lambda a, W, s=s: expit(np.where(a == 1, 0.3, -0.3) + 0.4 * W[:, 0] + s * W[:, 1])
        summary(f"shared index, slope {s} on W2 (prognostic only)", g_ba, q)
    # weaker treatment-instrument signal, strong shared prognosis
    g_w = lambda W: expit(0.4 * W[:, 0] + 0.8 * W[:, 2])
    for s in (2.5, 3.5):
        q = lambda a, W, s=s: expit(np.where(a == 1, 0.3, -0.3) + 0.8 * W[:, 0] + s * W[:, 1])
        summary(f"g weak, shared W2 slope {s}", g_w, q)
