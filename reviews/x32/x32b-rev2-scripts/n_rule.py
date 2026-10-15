"""C2, C4, C7: the rev 2.1 n rule, with the per-cell clause and the union-bound shares.

Rule (declared before any pilot).  At R_REF = 2,400 replicates, the robust reading of the
pilot standardized biases (rev21_rules.robust_probability): X32a's pooled reading (pilot-noise
covariance corr / R0, tau at its 80% bound; one group per scenario for a primary, tau read
from every property family of the study together for a family), after a declared outlier
test removes the most extreme cell of a judged group and reads it alone (level 0.01,
Bonferroni over the group's cells).  n doubles when the predictive probability is below the
group's share: 1 - 0.016333 / 2 for a primary, 1 - 0.016333 / F for a property family
(F = 3 IPSI, 6 SDR).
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
    flagged = fire = 0
    quiet_red = 0.0
    for _ in range(sims):
        values = [t + ch @ rng.standard_normal(len(corr)) / np.sqrt(PILOT) for t in truths]
        f, k = R.n_rule_fires(values, noise, R.PRIMARY_CLAUSE_SHARE)
        fire += f; flagged += k > 0
        if not f:
            quiet_red += R.red_bound(truths)
    return flagged / sims, fire / sims, quiet_red / sims


def family(study, target, *, common=0.0, cells=(), sims=2000, seed=202):
    fams = FAMILIES[study]
    share = R.family_share(len(fams))
    chol = {f: np.linalg.cholesky(c + 1e-12 * np.eye(len(c))) for f, c in fams.items()}
    rng = np.random.default_rng(seed)
    flagged = fire = 0
    quiet_red = 0.0
    for _ in range(sims):
        groups, truth = {}, None
        for f, c in fams.items():
            t = truth_vector(len(c), common, cells) if f == target else np.zeros(len(c))
            if f == target:
                truth = t
            groups[f] = (t + chol[f] @ rng.standard_normal(len(c)) / np.sqrt(PILOT), c / PILOT)
        v, n = groups[target]
        extra = [g for f, g in groups.items() if f != target]
        f, k = R.n_rule_fires([v], [n], share, extra=extra)
        fire += f; flagged += k > 0
        if not f:
            quiet_red += R.red_bound([truth])
    return flagged / sims, fire / sims, quiet_red / sims


def show(label, out):
    flagged, fire, qr = out
    print(f"  {label}: P(fire) {fire:.4f}; P(outlier flagged) {flagged:.4f}; P(quiet and red at 2,400) {qr:.4f}", flush=True)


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
