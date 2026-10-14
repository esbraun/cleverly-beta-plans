"""M4, L6: what X32a's pooled calibration rule returns when every SE ratio is exactly 1.

IPSI arms C1 (15 labels), C3 (5) on BINARY and C6 (5) on CONTINUOUS (Kim influence-curve
correlations).  Pilot: 2,000 draws per arm, pilot-noise covariance rho^2 / (2 (R0 - 1))
(X32a calibration_groups); tau read from every arm together (heterogeneity_bound).  For each
simulated pilot, the family-wise pass probability (X32a calibration_family_pass_probability)
is evaluated on a grid of R; the rule's R is the first grid value that reaches the target.
Also: the same for the C6 arm alone against its share 0.98338^(1/4).
"""
from __future__ import annotations

import numpy as np

import rev2_rules as R
from tests.studies import ltmle_repeated_law as L

P, K = R.P, R.K
FIVE = [(0.5, 3, None), (1.0, 3, None), (2.0, 3, None), (0.5, 3, 1.0), (2.0, 3, 1.0)]
c1 = R.ipsi_correlations(R.IPSI_PRIMARY)
c3 = R.ipsi_correlations(FIVE)
PC = L.with_latent(L.CONTINUOUS.paths); WC = PC["p"].to_numpy()
cur = {}
for d in (0.5, 1.0, 2.0):
    psi, phi, _ = K.eif(PC, WC, d, 3); cur[d] = phi - psi
S = np.array([cur[d] if ref is None else cur[d] - cur[ref] for d, h, ref in FIVE])
cov = (S * WC) @ S.T; c6 = cov / np.outer(np.sqrt(np.diag(cov)), np.sqrt(np.diag(cov)))
ARMS = [c1, c3, c6]
R0 = 2000
GRID = (4000, 8000, 12000, 16000, 24000, 32000, 50000)


def run(target, sims=1000, seed=5, true_ratio=1.0):
    rng = np.random.default_rng(seed)
    sr = 1 / (2 * (R0 - 1))
    chols = [np.linalg.cholesky(c ** 2 + 1e-12 * np.eye(len(c))) for c in ARMS]
    needed, c6_needed, taus = [], [], []
    for _ in range(sims):
        groups = [P.PilotGroup(true_ratio + np.sqrt(sr) * ch @ rng.standard_normal(len(c)), sr * c ** 2) for ch, c in zip(chols, ARMS)]
        tau = P.heterogeneity_bound(groups); taus.append(tau)
        hit = c6hit = None
        for r in GRID:
            if hit is None and P.calibration_family_pass_probability(r, groups, tau) >= target:
                hit = r
            if c6hit is None and P.calibration_family_pass_probability(r, [groups[2]], tau) >= target ** 0.25:
                c6hit = r
            if hit is not None and c6hit is not None:
                break
        needed.append(hit or np.inf); c6_needed.append(c6hit or np.inf)
    return np.array(needed), np.array(c6_needed), np.array(taus)


for target in (0.95, R.SIZED_PASS):
    need, c6n, taus = run(target)
    dist = ", ".join(f"<= {g}: {np.mean(need <= g):.3f}" for g in GRID)
    print(f"target {target:.5f}: P(rule's R on the grid) {dist}; > 50,000: {np.mean(np.isinf(need)):.3f}")
    print(f"  C6 alone at {target ** 0.25:.5f}: > 50,000 with P = {np.mean(np.isinf(c6n)):.3f}")
    print(f"  tau bound: P(tau = 0) = {np.mean(taus == 0):.3f}; median {np.median(taus):.4f}; 90th pct {np.quantile(taus, 0.9):.4f}")
