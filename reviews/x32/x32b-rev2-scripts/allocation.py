"""M4, M1, L7: the study-wide allocation and the sizes it changes.

Allocation (declared before any pilot), per study:
  discrimination checks   0.999 in all; each of k checks must pass with >= 1 - 0.001 / k
  primary                 s = (0.95 / 0.999)^(1/3); coverage clause sqrt(s), bias clause sqrt(s)
  calibration             s (C1, C3, C6, SDR C5 one-sided, C4 joint band)
  property bias checks    s; each of F families s^(1/F)
The instruments draw disjoint streams, so the study passes with probability >= the product.

X32b has no pilot yet.  The sizes below apply the rules to X32a's pilots on the same law
(the planning proxy the plan already uses) and to declared uniform pilots.
"""
from __future__ import annotations

import numpy as np
from scipy.stats import beta, binom, norm

import rev2_rules as R
from tests.studies import ltmle_repeated_law as L

P = R.P
s = R.SIZED_PASS
print(f"shares: discrimination {R.DISCRIMINATION_PASS}; each sized instrument {s:.5f}; "
      f"primary coverage {R.PRIMARY_COVERAGE_PASS:.5f}, primary bias {R.PRIMARY_BIAS_PASS:.5f}; "
      f"product {R.DISCRIMINATION_PASS * s ** 3:.5f}")
print(f"rev 1 per-instrument 0.95 on X32a's pins: 0.95 x 0.9523 x 0.961 = {0.95 * 0.9523 * 0.961:.3f}")

# ------------------------------------------------------------------ primary
print("--- primary_replicates, coverage clause at", round(R.PRIMARY_COVERAGE_PASS, 5))
for target in (0.95, R.PRIMARY_COVERAGE_PASS):
    P.FAMILY_WISE_PASS = target
    print(f"  target {target:.5f}: X32a P1 (13 cells, 2,000 draws, 2 implementations) R = "
          f"{P.primary_replicates(P.PRIMARY_PILOT_COVERED, P.PRIMARY_PILOT_REPLICATES)}")
    for cov in (0.95, 0.945, 0.94, 0.935, 0.93):
        out = []
        for cells, impl, tag in ((26, 2, "SDR 26 cells x 2 impl"), (30, 1, "IPSI 30 cells")):
            for pilot in (400, 2000):
                covered = {f"c{i}": int(round(cov * pilot)) for i in range(cells)}
                try:
                    r = P.primary_replicates(covered, pilot, implementations=impl)
                except ValueError:
                    r = ">50,000"
                out.append(f"{tag} pilot {pilot}: {r}")
        print(f"    every cell at pilot coverage {cov}: " + "; ".join(out))
P.FAMILY_WISE_PASS = 0.95

# ------------------------------------------------------------------ calibration
margins = R.MARGINS
z = R.Z99


def one_sided_pass(replicates: int, ratio: np.ndarray) -> np.ndarray:
    """M1: SDR C5, the lower half of the calibration rule.  The 99% interval's lower end of the
    SE ratio clears 0.93, and the exact coverage interval's lower end clears 0.92, at the
    Wald coverage."""
    ratio = np.asarray(ratio, dtype=float)
    spread = ratio / np.sqrt(2.0 * (replicates - 1))
    se = 1.0 - norm.cdf((margins.calibration_se_ratio[0] + z * spread - ratio) / spread)
    tail = (1.0 - margins.confidence_level) / 2.0
    counts = np.arange(1, replicates + 1)
    lower = beta.ppf(tail, counts, replicates - counts + 1)
    first = int(counts[lower >= margins.calibration_coverage[0]][0])
    wald = 2.0 * norm.cdf(norm.ppf(1.0 - margins.alpha / 2.0) * ratio) - 1.0
    return se * binom.sf(first - 1, replicates, wald)


def joint_band_pass(replicates: int, coverage: float) -> float:
    """C4: the exact interval of the joint coverage lies inside [0.92, 0.98]."""
    acc = P._accepted_counts(replicates)
    return float(binom.cdf(acc[1], replicates, coverage) - binom.cdf(acc[0] - 1, replicates, coverage))


def calibration_rule(ratios, one_sided_arms=(), joint_coverage=None, target=s):
    groups = P.calibration_groups(ratios, P.CALIBRATION_PILOT_REPLICATES)
    tau = P.heterogeneity_bound(groups)
    arms = []
    for name in ratios:
        arm = name.split("__", 1)[1]
        if arm not in arms:
            arms.append(arm)
    replicates = P.BUDGET_STEP
    while True:
        cells = []
        for arm in arms:
            size = sum(1 for n in ratios if n.endswith("__" + arm))
            if arm in one_sided_arms:
                fn = lambda r, R_=replicates: one_sided_pass(R_, r)
            else:
                fn = lambda r, R_=replicates: P._calibration_pass(R_, r)
            cells += [fn] * size
        prob = P.pooled_pass_probability(groups, tau, cells)
        if joint_coverage is not None:
            prob *= joint_band_pass(replicates, joint_coverage)
        if prob >= target:
            return replicates, prob
        replicates += P.BUDGET_STEP


ratios = P.CALIBRATION_PILOT_RATIOS
no_boost = {k: v for k, v in ratios.items() if not k.endswith("crossfit_boosted")}
print("--- calibration rule on X32a's P2 ratios (2,000 draws per arm)")
for label, rs, one, joint, target in (
    ("rev 1 / X32a reading: 4 arms two-sided, no C4, 0.95", ratios, (), None, 0.95),
    ("4 arms two-sided, no C4, at s", ratios, (), None, s),
    ("SDR rev 2: C1, C3, C6 two-sided, C5 one-sided, C4 at 0.95, at s", ratios, ("crossfit_boosted",), 0.95, s),
    ("SDR rev 2, C4 read at 0.945", ratios, ("crossfit_boosted",), 0.945, s),
    ("IPSI rev 2: C1, C3, C6 two-sided, C5 reported, C4 at 0.95, at s", no_boost, (), 0.95, s),
):
    r, prob = calibration_rule(rs, one, joint, target)
    print(f"  {label}: R = {r} (pass probability {prob:.4f})")
for R_ in (8000, 8400, 9600):
    print(f"  C5 one-sided cell at ratio 1.0162 (X32a boosted arm mean), R = {R_}: {float(one_sided_pass(R_, 1.0162)):.6f}; "
          f"two-sided: {float(P._calibration_pass(R_, np.asarray(1.0162))):.6f}")

# ------------------------------------------------------------------ properties
print("--- property_bias_replicates on X32a's P4 biases (300 draws), each family at s^(1/6)")
for target in (0.95, s):
    P.FAMILY_WISE_PASS = target
    sizes = P.property_bias_replicates(P.PROPERTY_PILOT_BIASES, P.PROPERTY_PILOT_REPLICATES)
    prob = P.property_bias_pass_probability(P.PROPERTY_PILOT_BIASES, P.PROPERTY_PILOT_REPLICATES, sizes)
    print(f"  target {target:.5f}: sizes {sizes}; product {prob:.4f}; total {sum(sizes.values())}")
P.FAMILY_WISE_PASS = 0.95

# ------------------------------------------------------------------ discrimination
print("--- discrimination checks: smallest standardized gap per family, P(pass) at the planning size")
B = L.BINARY
def gap(limit, label, n):
    plan, ref, h = P.label_parts(label)
    plan_ = P._PLAN[plan]
    truth = P.TRUTH[P.label_estimand(label)] if False else (
        B.counterfactual(plan_, h) - (B.counterfactual(P._PLAN[ref], h) if ref else 0.0))
    sd = B.eif_sd(plan_, h, reference=P._PLAN[ref] if ref else None)
    return (limit - truth) / (sd / np.sqrt(n))
rev = {lab: (P.REVERSED_TRUTH[lab] - B.counterfactual(L.RULE, int(lab[-1]))) / (B.eif_sd("reversed", int(lab[-1])) / np.sqrt(2000)) for lab in P.RULE_LABELS}
hf = {lab: gap(P.HISTORY_FREE_LIMIT[lab], lab, 2000) for lab in P.HISTORY_LABELS}
print("  SDR C7 reversed-rule gaps at n = 2,000:", {k: round(v, 2) for k, v in rev.items()})
print("  SDR N2 history-free gaps at n = 2,000:", {k: round(v, 2) for k, v in hf.items()})
checks = {
    # study: (family, smallest |gap| in EIF-SE at its n, number of checks, planning R)
    "SDR": [
        ("C2 both_wrong", 0.76, 5, 1400), ("correction_necessity control + displacement", 0.79, 10, 1600),
        ("C7 reversed rule + displacement", min(abs(v) for v in rev.values()), 4, 2000),
        ("N1 absorbing + displacement", 22.8, 12, 2800), ("N2 history-free + displacement", min(abs(v) for v in hf.values()), 6, 1200),
        ("N3 Markov + displacement", 0.91, 10, 1200), ("calibration controls (shrunken SE, noise)", None, 26, 8000),
        ("C4 pointwise control", None, 1, 8000),
    ],
    "IPSI": [
        ("single_robustness control + displacement", 1.94, 8, 1400), ("N1 absorbing + displacement", 22.8, 12, 2800),
        ("N2 history-free + displacement", 0.88, 4, 1200), ("calibration controls (shrunken SE, noise)", None, 30, 8000),
        ("C4 pointwise control", None, 1, 8000),
    ],
}
for study, rows in checks.items():
    k = sum(r[2] for r in rows)
    need = 1 - (1 - R.DISCRIMINATION_PASS) / k
    worst = 1.0
    for fam, g, count, size in rows:
        if g is None:
            continue
        p = P.bias_discriminated_probability(g, size)
        worst = min(worst, p)
        print(f"  {study} {fam}: smallest gap {g:.2f} at R = {size}: P(pass) = 1 - {1 - p:.1e}")
    print(f"  {study}: {k} checks; each needs >= 1 - {(1 - R.DISCRIMINATION_PASS) / k:.1e}; worst sampled bias check 1 - {1 - worst:.1e}")
for name, ratio in (("shrunken SE (0.70 x a ratio of 1)", 0.70), ("noise arm (1 / sqrt 2)", 2 ** -0.5)):
    spread = ratio / np.sqrt(2.0 * (8000 - 1))
    zz = (margins.calibration_se_ratio[0] - z * spread - ratio) / spread
    print(f"  {name}: the 99% interval clears the band's lower end 0.93 at R = 8,000 with log10 P(not) = {norm.logsf(zz) / np.log(10):.0f}")
