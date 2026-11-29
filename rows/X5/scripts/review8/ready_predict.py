"""Review 8: the chance that the fresh static calibration screen (plan 5.1, `calibration_decision`
at cleverly-tmle 875a173) passes under the weighted submodel, given every static-1 reading.

Truth state per row (study learners, weighted submodel):
- S rows: the static-1 extended pilot (4,000 draws, pooled submodel) pooled with the remedy
  check's 2,000 fresh draws (tmle arm), by inverse variance for the SE ratio and by counts for the
  coverage, plus the paired weighted - tmle change (`remedy_paired.txt`; iie_rr from
  `remedy_Spilot.txt`). Rows without remedy data keep their extended-pilot value.
- S0, Sv, S_cont rows: the extended-pilot value plus the paired change of `remedy_paired.txt`
  (400 draws), where there is one.
"central" uses that state; "half" moves every row halfway to SE ratio 1 and coverage 0.95, a
crude allowance for selection of the largest departures. Each scenario simulates the fresh pilot:
SE-ratio readings N(true, bootstrap SD of the static-1 row), coverage Binomial(4,000, p) / 4,000,
the follow-up law's 12,000 extra draws likewise, rows independent ("indep") or with a shared
law-level component carrying half the variance ("rho=0.5"), and applies the declared rule: 3.56
SD confirms, 2.576 to 3.56 sends the law to stage 2, which confirms beyond 3.56 SD at 16,000.
Prints P(no confirmed departure) and the per-law confirmation chance.
Usage: ready_predict.py [sims]"""
import sys
import numpy as np
import pandas as pd

ext = pd.read_csv("../../pilots/static-1/mediation_static_pilot_calibration_extended.csv")
fresh = {  # remedy_S.txt, arm study, tmle: (SE ratio, bootstrap SD, coverage), 2,000 draws
    "theta10": (1.025, 0.016, 0.953), "ide": (1.017, 0.016, 0.952), "iie": (1.011, 0.016, 0.950),
    "ite": (1.006, 0.016, 0.950), "iie_rr": (1.015, 0.017, 0.947)}
paired = {  # weighted - tmle: (SE ratio, coverage)
    ("S", "theta10"): (0.006, 0.0045), ("S", "ide"): (0.004, 0.0045), ("S", "iie"): (-0.006, 0.0030),
    ("S", "ite"): (0.000, -0.0005), ("S", "iie_rr"): (0.003, 0.003),
    ("S0", "theta10"): (-0.008, -0.0025), ("S0", "nde"): (-0.005, -0.0025),
    ("S0", "nie"): (-0.020, 0.0), ("S0", "nte"): (0.0, 0.0),
    ("Sv", "theta10"): (-0.025, -0.0025), ("Sv", "ide"): (-0.016, -0.0025),
    ("Sv", "iie"): (-0.045, -0.0075), ("Sv", "ite"): (-0.001, -0.0025),
    ("S_cont", "theta10"): (0.010, 0.0125), ("S_cont", "ide"): (0.011, 0.0025),
    ("S_cont", "iie"): (0.006, 0.0025), ("S_cont", "ite"): (0.001, 0.005)}
rows = []
for _, r in ext.iterrows():
    se, cov = r.se_ratio, r.coverage
    if r.law == "S" and r.label in fresh:
        f_se, f_sd, f_cov = fresh[r.label]
        w1, w2 = 1 / r.se_ratio_bootstrap_sd ** 2, 1 / f_sd ** 2
        se = (w1 * se + w2 * f_se) / (w1 + w2)
        cov = (4000 * cov + 2000 * f_cov) / 6000
    d = paired.get((r.law, r.label), (0.0, 0.0))
    rows.append((r.law, r.label, se + d[0], cov + d[1], r.se_ratio_bootstrap_sd))
Z1, Z2 = 2.5758, 3.5608  # bonferroni_z(27) = norm.ppf(1 - 0.005 / 27)
laws = sorted({r[0] for r in rows})
rng = np.random.default_rng(20261129)
sims = int(sys.argv[1]) if len(sys.argv) > 1 else 20000


def simulate(state, rho):
    conf_law = {l: 0 for l in laws}
    clean = 0
    for _ in range(sims):
        any_conf = False
        shared = {l: rng.standard_normal(2) for l in laws}
        for law in laws:
            rs = [r for r in state if r[0] == law]
            a = np.sqrt(rho); b = np.sqrt(1 - rho)
            x_se = np.array([se + bsd * (a * shared[law][0] + b * rng.standard_normal()) for _, _, se, _, bsd in rs])
            x_cv = np.array([p + np.sqrt(p * (1 - p) / 4000) * (a * shared[law][1] + b * rng.standard_normal())
                             for _, _, _, p, _ in rs])
            bsd = np.array([r[4] for r in rs]); cb = np.sqrt(0.95 * 0.05 / 4000)
            d_se, d_cv = np.abs(x_se - 1) / bsd, np.abs(x_cv - 0.95) / cb
            conf = np.any(d_se > Z2) or np.any(d_cv > Z2)
            zone = np.any((d_se > Z1) & (d_se <= Z2)) or np.any((d_cv > Z1) & (d_cv <= Z2))
            if zone:  # stage 2: 12,000 more draws, all rows re-read on 16,000
                e = rng.standard_normal(2)
                y_se = np.array([se + bsd_ / np.sqrt(3) * (a * e[0] + b * rng.standard_normal())
                                 for (_, _, se, _, bsd_) in rs])
                y_cv = np.array([p + np.sqrt(p * (1 - p) / 12000) * (a * e[1] + b * rng.standard_normal())
                                 for _, _, _, p, _ in rs])
                p_se, p_cv = (x_se + 3 * y_se) / 4, (x_cv + 3 * y_cv) / 4
                cb2 = np.sqrt(0.95 * 0.05 / 16000)
                conf = conf or np.any(np.abs(p_se - 1) / (bsd / 2) > Z2) or np.any(np.abs(p_cv - 0.95) / cb2 > Z2)
            if conf:
                conf_law[law] += 1; any_conf = True
        clean += not any_conf
    return clean / sims, {l: conf_law[l] / sims for l in laws}


print("truth state (law, row, SE ratio, coverage):")
for r in rows:
    if abs(r[2] - 1) > 0.015 or abs(r[3] - 0.95) > 0.004:
        print(f"  {r[0]:6s} {r[1]:8s} {r[2]:.3f} {r[3]:.4f}")
half = [(l, k, 1 + (se - 1) / 2, 0.95 + (p - 0.95) / 2, bsd) for l, k, se, p, bsd in rows]
nominal = [(l, k, 1.0, 0.95, bsd) for l, k, se, p, bsd in rows]
for name, st in (("nominal", nominal), ("central", rows), ("half", half)):
    for rho in (0.0, 0.5):
        pc, pl = simulate(st, rho)
        print(f"{name:8s} rho={rho}: P(no confirmed departure) {pc:.3f}; confirmed by law "
              + ", ".join(f"{l} {v:.3f}" for l, v in pl.items()))
