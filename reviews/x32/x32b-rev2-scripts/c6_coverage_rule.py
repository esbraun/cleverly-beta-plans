"""C3: the rev 2.1 C6 n rule, keyed to the gate C6 has (the coverage band), not to the 0.25
bias margin, which no C6 gate checks.

C6 (IPSI, X32a CONTINUOUS, 5 cells) is gated on the SE-ratio band and the coverage band.  A
standardized bias b lowers the Wald coverage to Phi(1.96 - b) - Phi(-1.96 - b) at SE ratio 1.
More replicates cure every bias at which that coverage lies inside [0.92, 0.98]; the
calibration rule prices it (bias-aware coverage half).  A larger n is the only cure for a bias
that fails the coverage band at the cap R_MAX = 50,000.  So the rule reads the cap:

  C6's n doubles when the predictive probability that every C6 cell passes the coverage half
  at R_MAX, at SE ratio 1 and its own bias, is below the C6 share 1 - 0.016333 / 4.  The
  reading is the n rule's robust reading (rev21_rules.robust_probability): pooled, tau from
  the bias pilots of every calibration arm, after the declared outlier test.

The bias pilot of each arm: cell biases with noise covariance corr / R0, Kim influence-curve
correlations (as c6_rule.py).  R0 is the calibration pilot size P5.
"""
from __future__ import annotations

import numpy as np
from scipy.optimize import brentq

import rev21_rules as R

FIVE = [(0.5, 3, None), (1.0, 3, None), (2.0, 3, None), (0.5, 3, 1.0), (2.0, 3, 1.0)]
PC = R.L.with_latent(R.L.CONTINUOUS.paths)
WC = PC["p"].to_numpy()
cur = {}
for d in (0.5, 1.0, 2.0):
    psi, phi, _ = R.K.eif(PC, WC, d, 3)
    cur[d] = phi - psi
S = np.array([cur[d] if ref is None else cur[d] - cur[ref] for d, h, ref in FIVE])
cov = (S * WC) @ S.T
C6 = cov / np.outer(np.sqrt(np.diag(cov)), np.sqrt(np.diag(cov)))
ARMS = [R.ipsi_correlations(R.IPSI_PRIMARY), R.ipsi_correlations(FIVE), C6]
CELL = R.coverage_half(R.R_MAX)

acc = R.P._accepted_counts(R.R_MAX)
print(f"C6 share {R.C6_SHARE:.6f}; accepted covered counts at {R.R_MAX}: {acc}")
for b in (0.0, 0.3, 0.4, 0.45, 0.5, 0.55):
    print(f"  bias {b}: Wald coverage {float(R.wald_coverage(1.0, b)):.4f}; coverage half passes at the cap with P {float(CELL(np.array(b))):.6f}")
edge = brentq(lambda b: float(CELL(np.array(b))) - 0.5, 0.3, 0.7)
print(f"  the coverage half at the cap passes with P = 0.5 at bias {edge:.3f}")


def simulate(pilot, *, common=0.0, cells=(), sims=2000, seed=31):
    rng = np.random.default_rng(seed)
    chols = [np.linalg.cholesky(c + 1e-12 * np.eye(len(c))) for c in ARMS]
    flagged = fire = 0
    for _ in range(sims):
        values, noise = [], []
        for i, c in enumerate(ARMS):
            t = np.zeros(len(c))
            if i == 2:
                t[:] = common
                for j, b in cells:
                    t[j] = b
            values.append(t + chols[i] @ rng.standard_normal(len(c)) / np.sqrt(pilot))
            noise.append(c / pilot)
        p, k = R.robust_probability([values[2]], [noise[2]], CELL, extra=list(zip(values[:2], noise[:2])))
        fire += p < R.C6_SHARE
        flagged += k > 0
    return flagged / sims, fire / sims


for pilot in (4000, 8000):
    p = simulate(pilot, sims=10_000)
    print(f"--- P5 at {pilot} draws per arm")
    print(f"  every cell unbiased, 10,000 sims: P(fire) {p[1]:.4f}; P(outlier flagged) {p[0]:.4f}", flush=True)
    for b in (0.12, 0.30, 0.40, 0.45, 0.50, 0.55, 0.60):
        p = simulate(pilot, common=b)
        print(f"  common C6 bias {b:.2f}: P(fire) {p[1]:.3f}; P(outlier flagged) {p[0]:.3f}", flush=True)
    for b in (0.45, 0.50, 0.60):
        p = simulate(pilot, cells=((0, b),))
        print(f"  one C6 cell at {b:.2f}: P(fire) {p[1]:.3f}; P(outlier flagged) {p[0]:.3f}", flush=True)
