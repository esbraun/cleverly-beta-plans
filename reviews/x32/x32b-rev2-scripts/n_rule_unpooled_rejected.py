"""C2, rejected option: a per-cell clause read without an outlier gate (every cell alone, union
bound over cells).  It fires on the max of 30 noisy cells under a safe common bias (0.81 at
0.08, 1.00 at 0.10, IPSI primary), so rev 2.1 gates it with an outlier test (n_rule.py).
The run was stopped after the IPSI primary rows; the .out holds those rows.

Original description:

Rule (declared before any pilot).  At R_REF = 2,400 replicates, two readings of the pilot
standardized biases:
  pooled    X32a's pooled reading (pilot-noise covariance corr / R0, tau at its 80% bound;
            one group per scenario for a primary, tau read from every property family of
            the study together for a family);
  per-cell  each cell alone, true bias N(pilot bias, 1 / R0), the union bound over cells.
n doubles when either predictive probability is below the group's share: 1 - 0.016333 / 2
for a primary, 1 - 0.016333 / F for a property family (F = 3 IPSI, 6 SDR).
For each true pattern this script reports P(fires) on 2,000-draw pilots, and
P(quiet and red): the probability that the rule stays quiet and the bias gate then fails at
2,400 replicates (union bound over cells given the truth).  R >= 2,400 after a quiet rule,
and a bias gate passes more often at a larger R for |bias| < 0.25, so 2,400 bounds it.
"""
from __future__ import annotations

import sys

import numpy as np

import rev21_rules as R

PILOT = 2_000
FIVE = ["never_t3", "always_t3", "rule_t3", "always_vs_never_t3", "rule_vs_never_t3"]
FAMILIES = {
    "IPSI": {
        "single_robustness": R.doubled(R.ipsi_correlations([(0.5, 3, None), (2.0, 3, None), (0.5, 3, 1.0), (2.0, 3, 1.0)])),
        "N1": R.doubled(R.ipsi_correlations([(d, h, None) for d in (0.5, 1.0, 2.0) for h in (2, 3)])),
        "N2": R.doubled(R.ipsi_correlations([(0.5, 3, None), (2.0, 3, None)])),
    },
    "SDR": {
        "C2": np.kron(np.ones((3, 3)), R.sdr_correlations(FIVE)),
        "correction_necessity": R.doubled(R.sdr_correlations(FIVE)),
        "C7": R.doubled(R.sdr_correlations(["rule_t2", "rule_t3"])),
        "N1": R.doubled(R.sdr_correlations([f"{p}_t{h}" for p in ("never", "always", "rule") for h in (2, 3)])),
        "N2": R.doubled(R.sdr_correlations(["never_t3", "always_t3", "always_vs_never_t3"])),
        "N3": R.doubled(R.sdr_correlations(FIVE)),
    },
}
RULED = {"IPSI": ("N1", "N2"), "SDR": ("N1",)}
PRIMARY = {"IPSI": R.ipsi_correlations(R.IPSI_PRIMARY), "SDR": R.sdr_correlations(R.SDR_PRIMARY)}


def truth_vector(size, common, cells):
    t = np.full(size, common)
    for i, b in cells:
        t[i] = b
    return t


def primary(study, *, common=0.0, cells=(), sims=2000, seed=101):
    corr = PRIMARY[study]
    ch = np.linalg.cholesky(corr + 1e-12 * np.eye(len(corr)))
    noise = [corr / PILOT, corr / PILOT]
    truths = [truth_vector(len(corr), common, cells), np.full(len(corr), common)]
    rng = np.random.default_rng(seed)
    pooled = per = fire = 0
    quiet_red = 0.0
    for _ in range(sims):
        values = [t + ch @ rng.standard_normal(len(corr)) / np.sqrt(PILOT) for t in truths]
        a, b = R.n_rule_fires_ungated(values, noise, R.PRIMARY_CLAUSE_SHARE)
        pooled += a; per += b; fire += a or b
        if not (a or b):
            quiet_red += R.red_bound(truths)
    return pooled / sims, per / sims, fire / sims, quiet_red / sims


def family(study, target, *, common=0.0, cells=(), sims=2000, seed=202):
    fams = FAMILIES[study]
    share = R.family_share(len(fams))
    chol = {f: np.linalg.cholesky(c + 1e-12 * np.eye(len(c))) for f, c in fams.items()}
    rng = np.random.default_rng(seed)
    pooled = per = fire = 0
    quiet_red = 0.0
    for _ in range(sims):
        groups, truth = {}, None
        for f, c in fams.items():
            t = truth_vector(len(c), common, cells) if f == target else np.zeros(len(c))
            if f == target:
                truth = t
            groups[f] = (t + chol[f] @ rng.standard_normal(len(c)) / np.sqrt(PILOT), c / PILOT)
        tau = R.P.heterogeneity_bound([R.P.PilotGroup(v, n) for v, n in groups.values()])
        v, n = groups[target]
        a, b = R.n_rule_fires_ungated([v], [n], share, tau=tau)
        pooled += a; per += b; fire += a or b
        if not (a or b):
            quiet_red += R.red_bound([truth])
    return pooled / sims, per / sims, fire / sims, quiet_red / sims


def show(label, out):
    pooled, per, fire, qr = out
    print(f"  {label}: P(fire) {fire:.4f} [pooled {pooled:.4f}, per-cell {per:.4f}]; P(quiet and red at 2,400) {qr:.4f}", flush=True)


print(R.SHARES_TEXT)
print("bias_pass at 2,400:", {b: round(float(R.bias_pass(np.array(b), 2400)), 5) for b in (0.10, 0.12, 0.13, 0.15, 0.18, 0.20, 0.25)})
which = sys.argv[1:] or ["primary", "family"]
if "primary" in which:
    for study in ("IPSI", "SDR"):
        print(f"--- {study} primary, 2 scenarios x {len(PRIMARY[study])} cells, pilot {PILOT}, share {R.PRIMARY_CLAUSE_SHARE:.6f}")
        show("every cell unbiased, 20,000 sims", primary(study, sims=20_000))
        for b in (0.05, 0.08, 0.10, 0.12, 0.15):
            show(f"common bias {b:.2f}", primary(study, common=b))
        for b in (0.10, 0.12, 0.13, 0.15, 0.18, 0.20, 0.25):
            show(f"one cell at {b:.2f}", primary(study, cells=((0, b),)))
        show("two correlated cells at 0.20", primary(study, cells=((0, 0.20), (1, 0.20))))
if "family" in which:
    for study in ("IPSI", "SDR"):
        for f in RULED[study]:
            print(f"--- {study} {f}, tau from every family, pilot {PILOT}, share {R.family_share(len(FAMILIES[study])):.6f}")
            show("every cell unbiased, 20,000 sims", family(study, f, sims=20_000))
            for b in (0.05, 0.08, 0.10, 0.12, 0.15):
                show(f"common bias {b:.2f}", family(study, f, common=b, sims=1000))
            for b in (0.15, 0.20):
                show(f"one cell at {b:.2f}", family(study, f, cells=((0, b),), sims=1000))
