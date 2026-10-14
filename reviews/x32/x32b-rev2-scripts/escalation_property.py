"""M3, H1 carried to the property families: the n rule with X32a's joint tau reading.

X32a's property reading (property_bias_replicates) gives each family its own mean and reads
one spread tau from every family of the study together.  The n rule of a family with a
declared n rule (N1 in both studies, N2 in IPSI) reads that reading: it fires when the
family's pooled predictive probability that every bias check passes at R_ref = 2,400 is
below the family's share 0.98338^(1/F).  Under exact unbiasedness of every cell of every
family, this script estimates P(the rule fires) for each such family and for any of them.

Pilot sizes: 'mixed' = 2,000 draws for a family with an n rule, 400 for the others.  Adopted: every property family pilots 2,000 draws.
"""
from __future__ import annotations

import numpy as np

import rev2_rules as R

FIVE = ["never_t3", "always_t3", "rule_t3", "always_vs_never_t3", "rule_vs_never_t3"]
STUDIES = {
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


def simulate(study, pilots, *, bias_family=None, bias=0.0, sims=4000, seed=7):
    fams = STUDIES[study]
    share = R.SIZED_PASS ** (1 / len(fams))
    rng = np.random.default_rng(seed)
    chol = {f: np.linalg.cholesky(c + 1e-12 * np.eye(len(c))) for f, c in fams.items()}
    fires = {f: 0 for f in RULED[study]}
    anyf = 0
    for _ in range(sims):
        groups = {}
        for f, c in fams.items():
            truth = np.full(len(c), bias if f == bias_family else 0.0)
            values = truth + chol[f] @ rng.standard_normal(len(c)) / np.sqrt(pilots[f])
            groups[f] = R.P.PilotGroup(values, c / pilots[f])
        tau = R.P.heterogeneity_bound(list(groups.values()))
        fired = False
        for f in RULED[study]:
            p = R.P.pooled_pass_probability([groups[f]], tau, lambda b: R.bias_pass(b, R.ESCALATION_REFERENCE_REPLICATES))
            if p < share:
                fires[f] += 1
                fired = True
        anyf += fired
    return share, {f: v / sims for f, v in fires.items()}, anyf / sims


for study in ("IPSI", "SDR"):
    fams = STUDIES[study]
    for label, pilots, sims in (
        ("all 400", {f: 400 for f in fams}, 4000),
        ("mixed (n-rule families 2,000, others 400)", {f: (2000 if f in RULED[study] else 400) for f in fams}, 4000),
        ("all 2,000 (adopted)", {f: 2000 for f in fams}, 20000),
    ):
        share, per, anyp = simulate(study, pilots, sims=sims)
        print(f"{study} [{label}] share {share:.5f}: P(fire | every cell unbiased) " + ", ".join(f"{f} {v:.4f}" for f, v in per.items()) + f"; any {anyp:.4f} ({sims} sims, MC se <= {np.sqrt(0.25/sims):.4f})")
    pilots = {f: 2000 for f in fams}
    for f in RULED[study]:
        for b in (0.05, 0.08, 0.10, 0.12, 0.15):
            _, per, _ = simulate(study, pilots, bias_family=f, bias=b, sims=1000)
            print(f"  {study} all 2,000: common bias {b:.2f} in {f}: P({f} fires) = {per[f]:.3f}")
