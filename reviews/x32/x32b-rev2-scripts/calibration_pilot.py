"""M4, L7: the calibration pilot size at which the rev 2 calibration rule stays feasible when
every SE ratio is exactly 1.

calibration_h0.py shows that on 2,000-draw pilots the rule at the share 0.98338 needs more than
50,000 replicates with P = 0.243 under exact calibration: the pilot's own noise, not the run's
size, then limits the predictive probability.  This script repeats that computation for pilot
sizes 2,000, 4,000, 6,000 and 8,000, for the IPSI arms (C1 15 labels, C3 5 and C6 5, Kim
influence-curve correlations) and for the SDR two-sided arms (C1 13 labels, C3 5, C6 5, X32a
label correlations; the one-sided C5 arm is easier and is left out).  Same reading as X32a's
calibration_replicates: tau at its 80% bound from every arm together, cap 50,000.
Pilot cost from timing_rev2.out (one fit per arm per draw).
"""
from __future__ import annotations

import numpy as np

import rev2_rules as R
from tests.studies import ltmle_repeated_law as L

P, K = R.P, R.K
FIVE = [(0.5, 3, None), (1.0, 3, None), (2.0, 3, None), (0.5, 3, 1.0), (2.0, 3, 1.0)]
PC = L.with_latent(L.CONTINUOUS.paths); WC = PC["p"].to_numpy()
cur = {}
for d in (0.5, 1.0, 2.0):
    psi, phi, _ = K.eif(PC, WC, d, 3); cur[d] = phi - psi
S = np.array([cur[d] if ref is None else cur[d] - cur[ref] for d, h, ref in FIVE])
cov = (S * WC) @ S.T; ipsi_c6 = cov / np.outer(np.sqrt(np.diag(cov)), np.sqrt(np.diag(cov)))
IPSI_ARMS = [R.ipsi_correlations(R.IPSI_PRIMARY), R.ipsi_correlations(FIVE), ipsi_c6]
T3 = ["never_t3", "always_t3", "rule_t3", "always_vs_never_t3", "rule_vs_never_t3"]
SDR_ARMS = [R.sdr_correlations(R.SDR_PRIMARY), R.sdr_correlations(T3), R.sdr_correlations(T3)]
GRID = tuple(range(4000, 50001, 4000)) + (50000,)

T = {}
for line in open(__file__.rsplit("/", 1)[0] + "/timing_rev2.out"):
    kind, n, folds, q, sec = line.split()
    T[(kind, int(n), int(folds), q)] = float(sec.rstrip("s"))
COST = {  # seconds per pilot draw over the arms simulated here plus the arms the pilot also runs
    "IPSI": T[("ipsi", 8000, 1, "backoff")] * 2 + T[("ipsi", 8000, 5, "backoff")],
    "SDR": T[("sdr", 8000, 1, "backoff")] * 2 + T[("sdr", 8000, 5, "backoff")] + T[("sdr", 8000, 5, "boosted")],
}


def run(arms, r0, target, sims=1000, seed=5):
    rng = np.random.default_rng(seed)
    sr = 1 / (2 * (r0 - 1))
    chols = [np.linalg.cholesky(c ** 2 + 1e-12 * np.eye(len(c))) for c in arms]
    needed = []
    for _ in range(sims):
        groups = [P.PilotGroup(1.0 + np.sqrt(sr) * ch @ rng.standard_normal(len(c)), sr * c ** 2) for ch, c in zip(chols, arms)]
        tau = P.heterogeneity_bound(groups)
        hit = np.inf
        for r in GRID:
            if P.calibration_family_pass_probability(r, groups, tau) >= target:
                hit = r
                break
        needed.append(hit)
    return np.array(needed)


for name, arms in (("IPSI", IPSI_ARMS), ("SDR", SDR_ARMS)):
    for r0 in (2000, 4000, 6000, 8000):
        need = run(arms, r0, R.SIZED_PASS)
        fin = need[np.isfinite(need)]
        print(f"{name} pilot {r0}: P(R > 50,000) = {np.mean(np.isinf(need)):.3f}; "
              f"P(R <= 12,000) = {np.mean(need <= 12000):.3f}; median R {np.median(need):.0f}; "
              f"90th pct {np.quantile(need, 0.9):.0f}; pilot cost {r0 * COST[name] / 3600:.1f} CPU-h", flush=True)
