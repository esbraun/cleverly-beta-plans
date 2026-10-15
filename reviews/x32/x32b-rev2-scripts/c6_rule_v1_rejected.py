"""L6: the n rule of the IPSI C6 arm (X32a CONTINUOUS law), and its firing probability.

Rule (declared before P5).  P5 draws 2,000 replicates per calibration arm at n = 8,000 and
records each gated cell's SE ratio and standardized bias.  The SE ratios take X32a's pooled
reading (calibration_groups; tau_r from every arm together).  The biases take the same reading
(noise corr / R0; tau_b from every arm together).  The C6 arm's predicted pass probability at
R_ref = 8,000 integrates the cell pass probability SE-half(r) x coverage-half(c(r, b)),
where c(r, b) = Phi(1.96 r - b) - Phi(-1.96 r - b) is the Wald coverage at SE ratio r and
standardized bias b.  The rule fires, and C6's n doubles, when that probability is below the
arm's share 0.98338^(1/4) (C1, C3, C6 and C4 share the calibration instrument).
"""
from __future__ import annotations

import numpy as np
from scipy.stats import binom, norm

import rev2_rules as R
from tests.studies import ltmle_repeated_law as L

P, K = R.P, R.K
margins = R.MARGINS
Z = R.Z99
ZA = float(norm.ppf(1 - margins.alpha / 2))
SHARE = R.SIZED_PASS ** (1 / 4)
R_REF = R.CALIBRATION_REFERENCE_REPLICATES
R0 = 2000

# correlations: C1 (15 labels) and C3 (5) on BINARY, C6 (5) on CONTINUOUS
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

acc = P._accepted_counts(R_REF)
nodes, weights = np.polynomial.hermite_e.hermegauss(11)
weights = weights / weights.sum()


def cell_pass(r, b):
    spread = r / np.sqrt(2.0 * (R_REF - 1))
    half = Z * spread
    lo, hi = margins.calibration_se_ratio
    se = np.maximum(norm.cdf((hi - half - r) / spread) - norm.cdf((lo + half - r) / spread), 0.0)
    c = norm.cdf(ZA * r - b) - norm.cdf(-ZA * r - b)
    return se * (binom.cdf(acc[1], R_REF, c) - binom.cdf(acc[0] - 1, R_REF, c))


def c6_probability(ratio_groups, bias_groups):
    tr = P.heterogeneity_bound(ratio_groups)
    tb = P.heterogeneity_bound(bias_groups)
    g_r, g_b = ratio_groups[2], bias_groups[2]
    mr = np.mean(g_r.values) + np.sqrt(g_r.mean_variance) * nodes
    mb = np.mean(g_b.values) + np.sqrt(g_b.mean_variance) * nodes
    rr = mr[:, None, None, None] + tr * nodes[None, None, :, None]
    bb = mb[None, :, None, None] + tb * nodes[None, None, None, :]
    inner = np.einsum("ijkl,k,l->ij", cell_pass(rr, bb), weights, weights)
    return float(np.einsum("ij,i,j->", inner ** len(g_r.values), weights, weights)), tr, tb


def simulate(true_ratio=1.0, true_bias=0.0, sims=4000, seed=11):
    rng = np.random.default_rng(seed)
    chols = [np.linalg.cholesky(c + 1e-12 * np.eye(len(c))) for c in ARMS]
    chols2 = [np.linalg.cholesky(c ** 2 + 1e-12 * np.eye(len(c))) for c in ARMS]
    sr = 1 / (2 * (R0 - 1))
    fires = 0
    for _ in range(sims):
        rg, bg = [], []
        for i, c in enumerate(ARMS):
            tr_ = true_ratio if i == 2 else 1.0
            tb_ = true_bias if i == 2 else 0.0
            r = tr_ + np.sqrt(sr) * chols2[i] @ rng.standard_normal(len(c))
            b = tb_ + chols[i] @ rng.standard_normal(len(c)) / np.sqrt(R0)
            rg.append(P.PilotGroup(r, sr * c ** 2)); bg.append(P.PilotGroup(b, c / R0))
        p, _, _ = c6_probability(rg, bg)
        fires += p < SHARE
    return fires / sims


print(f"C6 arm share {SHARE:.5f}; R_ref {R_REF}; accepted coverage counts {acc}")
print(f"cell pass at r = 1, b = 0: {float(cell_pass(np.array(1.0), np.array(0.0))):.6f}; at b = 0.3: {float(cell_pass(np.array(1.0), np.array(0.3))):.6f}; at b = 0.5: {float(cell_pass(np.array(1.0), np.array(0.5))):.6f}")
p0 = simulate(sims=10000)
print(f"P(fire | ratio 1, bias 0 in every cell) = {p0:.4f} (10,000 sims, MC se {np.sqrt(max(p0*(1-p0),1e-12)/10000):.4f})")
for b in (0.2, 0.3, 0.4, 0.5):
    print(f"  C6 common bias {b}: P(fire) = {simulate(true_bias=b, sims=1000):.3f}")
for r in (0.96, 0.95, 0.94):
    print(f"  C6 common SE ratio {r}: P(fire) = {simulate(true_ratio=r, sims=1000):.3f}")
