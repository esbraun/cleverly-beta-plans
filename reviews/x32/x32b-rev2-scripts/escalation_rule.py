"""H1, M3: firing probability of the rev 2 n rule, at zero bias and under bias.

Rule (declared before the pilot).  Read the pilot standardized biases with X32a's pooled
reading: one group per scenario (primary) or per family (property), pilot-noise covariance
corr / R0 with corr the efficient-influence-curve correlation of the labels, and tau at its
80% upper bound (heterogeneity_bound).  The rule fires, and n doubles, when the pooled
predictive probability that every bias check passes at R_ref = 2,400 replications is below
the check's allocated share.  Shares: primary bias clause 0.99165 (sqrt of 0.98338); a
property family 0.98338^(1/F), F the number of gated property families of the study.

Bias checks pass more often as R grows (for |true bias| < 0.25), so the firing probability
at R_ref = 2,400 bounds it for every R >= 2,400.
"""
from __future__ import annotations

import rev2_rules as R

ipsi_prim = R.ipsi_correlations(R.IPSI_PRIMARY)
sdr_prim = R.sdr_correlations(R.SDR_PRIMARY)

IPSI_F = 3  # single_robustness, N1, N2
SDR_F = 6  # C2, correction_necessity, C7, N1, N2, N3
fam = {
    "IPSI single_robustness (8 cells)": (
        R.doubled(R.ipsi_correlations([(0.5, 3, None), (2.0, 3, None), (0.5, 3, 1.0), (2.0, 3, 1.0)])), IPSI_F),
    "IPSI N1 repeated_outcome_necessity (12 cells)": (
        R.doubled(R.ipsi_correlations([(d, h, None) for d in (0.5, 1.0, 2.0) for h in (2, 3)])), IPSI_F),
    "IPSI N2 outcome_history_necessity (4 cells)": (
        R.doubled(R.ipsi_correlations([(0.5, 3, None), (2.0, 3, None)])), IPSI_F),
    "SDR C2 double_robustness (15 cells)": (
        R.np.kron(R.np.ones((3, 3)), R.sdr_correlations(["never_t3", "always_t3", "rule_t3", "always_vs_never_t3", "rule_vs_never_t3"])), SDR_F),
    "SDR correction_necessity (10 cells)": (
        R.doubled(R.sdr_correlations(["never_t3", "always_t3", "rule_t3", "always_vs_never_t3", "rule_vs_never_t3"])), SDR_F),
    "SDR C7 rule_necessity (4 cells)": (R.doubled(R.sdr_correlations(["rule_t2", "rule_t3"])), SDR_F),
    "SDR N1 repeated_outcome_necessity (12 cells)": (
        R.doubled(R.sdr_correlations([f"{p}_t{h}" for p in ("never", "always", "rule") for h in (2, 3)])), SDR_F),
    "SDR N2 outcome_history_necessity (6 cells)": (
        R.doubled(R.sdr_correlations(["never_t3", "always_t3", "always_vs_never_t3"])), SDR_F),
    "SDR N3 full_history_necessity (10 cells)": (
        R.doubled(R.sdr_correlations(["never_t3", "always_t3", "rule_t3", "always_vs_never_t3", "rule_vs_never_t3"])), SDR_F),
}

print(f"shares: sized instrument {R.SIZED_PASS:.5f}; primary bias clause {R.PRIMARY_BIAS_PASS:.5f}; "
      f"IPSI family {R.SIZED_PASS ** (1 / IPSI_F):.5f}; SDR family {R.SIZED_PASS ** (1 / SDR_F):.5f}")
print("--- primary, two independent scenarios, R_ref = 2,400")
for name, corr in (("IPSI primary (2 x 15 cells)", ipsi_prim), ("SDR primary (2 x 13 cells)", sdr_prim)):
    for pilot in (400, 2000):
        p0, se0 = R.simulate_rule([corr, corr], pilot, R.PRIMARY_BIAS_PASS, sims=20_000)
        print(f"{name}, pilot {pilot}: P(fire | every cell unbiased) = {p0:.4f} (MC se {se0:.4f})")
    for b in (0.05, 0.08, 0.10, 0.12, 0.15):
        p, _ = R.simulate_rule([corr, corr], 2000, R.PRIMARY_BIAS_PASS, common_bias=b, sims=2_000)
        print(f"  pilot 2000, common bias {b:.2f}: P(fire) = {p:.3f}")
    for b in (0.15, 0.20, 0.25):
        p, _ = R.simulate_rule([corr, corr], 2000, R.PRIMARY_BIAS_PASS, one_cell_bias=b, sims=2_000)
        print(f"  pilot 2000, one cell at bias {b:.2f}, rest 0: P(fire) = {p:.3f}")
print("--- property families, R_ref = 2,400, tau read from the family alone (not adopted; escalation_property.py reads tau jointly)")
for name, (corr, F) in fam.items():
    target = R.SIZED_PASS ** (1 / F)
    row = []
    for pilot in (400, 2000):
        p0, se0 = R.simulate_rule([corr], pilot, target, sims=4_000)
        row.append(f"pilot {pilot}: P(fire|0) = {p0:.4f} (se {se0:.4f})")
    print(f"{name}: " + "; ".join(row))
