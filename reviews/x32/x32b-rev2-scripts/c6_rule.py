"""L6: the n rules of the IPSI C6 arm (X32a CONTINUOUS law), and their firing probability.

P5 draws 2,000 replicates per calibration arm (C1, C3, C6) at n = 8,000 and records each
gated cell's SE ratio and standardized bias.  Both take X32a's pooled reading, with tau read
from every arm together.  Share: 0.98338^(1/4) (C1, C3, C6 and C4 share the calibration
instrument).

Rule B (bias, the H1 rule): C6's n doubles when the pooled predictive probability that every
C6 cell's bias lies inside the 0.25 margin at R_ref = 2,400 is below the share.
Rule C (calibration): C6's n doubles when the pooled predictive probability that every C6
cell passes the two-sided calibration rule at the rule's cap of 50,000 replicates is below
the share, the cell probability being SE-half(r) x coverage-half(c(r, b)) with
c(r, b) = Phi(1.96 r - b) - Phi(-1.96 r - b).  No replicate count then cures the arm.

Rejected first version (c6_rule_v1_rejected.py, .out): rule C read at R = 8,000 fires with
P = 0.83 at ratio 1 and bias 0, because it treats a sizing shortfall that more replicates
cure as a reason to move n.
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
R_CAP = 50_000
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

acc = P._accepted_counts(R_CAP)
nodes, weights = np.polynomial.hermite_e.hermegauss(11)
weights = weights / weights.sum()


def cell_pass(r, b):
    spread = r / np.sqrt(2.0 * (R_CAP - 1))
    half = Z * spread
    lo, hi = margins.calibration_se_ratio
    se = np.maximum(norm.cdf((hi - half - r) / spread) - norm.cdf((lo + half - r) / spread), 0.0)
    c = norm.cdf(ZA * r - b) - norm.cdf(-ZA * r - b)
    return se * (binom.cdf(acc[1], R_CAP, c) - binom.cdf(acc[0] - 1, R_CAP, c))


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


def bias_rule_probability(bias_groups):
    tb = P.heterogeneity_bound(bias_groups)
    return P.pooled_pass_probability([bias_groups[2]], tb, lambda b: R.bias_pass(b, R.ESCALATION_REFERENCE_REPLICATES))


def simulate(true_ratio=1.0, true_bias=0.0, sims=4000, seed=11):
    rng = np.random.default_rng(seed)
    chols = [np.linalg.cholesky(c + 1e-12 * np.eye(len(c))) for c in ARMS]
    chols2 = [np.linalg.cholesky(c ** 2 + 1e-12 * np.eye(len(c))) for c in ARMS]
    sr = 1 / (2 * (R0 - 1))
    fires = {"B": 0, "C": 0, "any": 0}
    for _ in range(sims):
        rg, bg = [], []
        for i, c in enumerate(ARMS):
            tr_ = true_ratio if i == 2 else 1.0
            tb_ = true_bias if i == 2 else 0.0
            r = tr_ + np.sqrt(sr) * chols2[i] @ rng.standard_normal(len(c))
            b = tb_ + chols[i] @ rng.standard_normal(len(c)) / np.sqrt(R0)
            rg.append(P.PilotGroup(r, sr * c ** 2)); bg.append(P.PilotGroup(b, c / R0))
        pc, _, _ = c6_probability(rg, bg)
        pb = bias_rule_probability(bg)
        fires["B"] += pb < SHARE; fires["C"] += pc < SHARE; fires["any"] += (pb < SHARE) or (pc < SHARE)
    return {k: v / sims for k, v in fires.items()}


print(f"C6 arm share {SHARE:.5f}; rule C cap {R_CAP}; accepted coverage counts {acc}")
for b in (0.0, 0.3, 0.5):
    print(f"rule C cell pass at r = 1, b = {b}: {float(cell_pass(np.array(1.0), np.array(b))):.6f}")
p0 = simulate(sims=10000)
print("P(fire | ratio 1, bias 0 in every cell), 10,000 sims: " + ", ".join(f"rule {k} {v:.4f}" for k, v in p0.items()))
for b in (0.08, 0.10, 0.12, 0.15, 0.3, 0.5):
    print(f"  C6 common bias {b}: " + ", ".join(f"rule {k} {v:.3f}" for k, v in simulate(true_bias=b, sims=1000).items()))
for r in (0.96, 0.95, 0.94, 0.93):
    print(f"  C6 common SE ratio {r}: " + ", ".join(f"rule {k} {v:.3f}" for k, v in simulate(true_ratio=r, sims=1000).items()))
