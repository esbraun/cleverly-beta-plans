"""Plan rev 8.1 (review 8 major 1): predicted ready() pass of the fresh static pilot under the
revised calibration route of 5.1, from every static-1 reading, plus the run's reading.

Usage: ready_predict8.py [sims]   (reads s8000_state.json, written by n8000_8.py)
       ready_predict8.py --run-r R   (only the designed chances of the conservative reading at R)

Built on review 8's ready_predict.py (same truth states, same screen simulation, same seeds
convention); the differences are the route:
- law S is gated at n = 8000: its 9 calibration rows (3 blocks, 3 effects, 3 log-ratio rows)
  take the weighted-submodel state measured at n = 8000 (n8000_8.py, study learners, pooled
  over x5s-review-n8000 and x5s-diag-n8000), with the bootstrap SD scaled to 4,000 draws; the
  n = 2000 S rows are readings and are not screened;
- S0, Sv and S_cont rows: the static-1 extended pilot (4,000 draws, pooled submodel) plus the
  paired weighted change of remedy_paired.txt, as review 8;
- the screen is unchanged (3.56 SD confirms, 2.576-3.56 sends the law to stage 2 at 16,000
  pooled draws), but a confirmed departure refuses only on the anti-conservative side (SE ratio
  below 1 or coverage below 0.95 at the confirming stage) or as a defect suspect (the SE ratio's
  99% interval wholly above 1.07); a departure confirmed only on the conservative side goes to the
  run under the conservative reading of guide/studies.md ("Red cells").
The run is then simulated at R = 4,000 for every gated row: calibrated (SE-ratio 99% interval
inside (0.93, 1.07), coverage 99% interval inside (0.92, 0.98)), conservative (SE-ratio interval
wholly above 1 with lower end <= 1.07, coverage interval lower end >= 0.92), or red.
Also prints the guide's designed chances of the conservative reading at R = 4,000, and the old
rule (any confirmed departure refuses, S gated at n = 2000) as a check against review 8.
"""
import json
import sys

import numpy as np
import pandas as pd
from scipy.stats import norm

EXT = "../../pilots/static-1/mediation_static_pilot_calibration_extended.csv"
FRESH = {  # remedy_S.txt, arm study, tmle: (SE ratio, bootstrap SD, coverage), 2,000 draws
    "theta10": (1.025, 0.016, 0.953), "ide": (1.017, 0.016, 0.952), "iie": (1.011, 0.016, 0.950),
    "ite": (1.006, 0.016, 0.950), "iie_rr": (1.015, 0.017, 0.947)}
PAIRED = {  # weighted - tmle (SE ratio, coverage), remedy_paired.txt / remedy_Spilot.txt
    ("S", "theta10"): (0.006, 0.0045), ("S", "ide"): (0.004, 0.0045), ("S", "iie"): (-0.006, 0.0030),
    ("S", "ite"): (0.000, -0.0005), ("S", "iie_rr"): (0.003, 0.003),
    ("S0", "theta10"): (-0.008, -0.0025), ("S0", "nde"): (-0.005, -0.0025),
    ("S0", "nie"): (-0.020, 0.0), ("S0", "nte"): (0.0, 0.0),
    ("Sv", "theta10"): (-0.025, -0.0025), ("Sv", "ide"): (-0.016, -0.0025),
    ("Sv", "iie"): (-0.045, -0.0075), ("Sv", "ite"): (-0.001, -0.0025),
    ("S_cont", "theta10"): (0.010, 0.0125), ("S_cont", "ide"): (0.011, 0.0025),
    ("S_cont", "iie"): (0.006, 0.0025), ("S_cont", "ite"): (0.001, 0.005)}
Z1, Z2, Z99 = 2.5758, 3.5608, 2.5758  # bonferroni_z(27) = norm.ppf(1 - 0.005 / 27)
C_FLOOR, R_RUN = 0.572, 4000


def state_2000():
    """Review 8's state: every law at n = 2000."""
    ext = pd.read_csv(EXT)
    rows = []
    for _, r in ext.iterrows():
        se, cov = r.se_ratio, r.coverage
        if r.law == "S" and r.label in FRESH:
            f_se, f_sd, f_cov = FRESH[r.label]
            w1, w2 = 1 / r.se_ratio_bootstrap_sd ** 2, 1 / f_sd ** 2
            se = (w1 * se + w2 * f_se) / (w1 + w2)
            cov = (4000 * cov + 2000 * f_cov) / 6000
        d = PAIRED.get((r.law, r.label), (0.0, 0.0))
        rows.append((r.law, r.label, se + d[0], cov + d[1], r.se_ratio_bootstrap_sd))
    return rows


def state_revised():
    rows = [r for r in state_2000() if r[0] != "S"]
    s8 = json.load(open("s8000_state.json"))
    for lab, v in s8.items():
        bsd = v["bootstrap_sd"] * np.sqrt(v["draws"] / 4000)
        rows.append(("S8000", lab, v["se_ratio"], v["coverage"], bsd))
    return rows


def simulate(state, rho, rule, rng, sims):
    laws = sorted({r[0] for r in state})
    refuse_law = {lw: 0 for lw in laws}
    passed = conservative_rows = red_given_pass = 0
    a, b = np.sqrt(rho), np.sqrt(1 - rho)
    for _ in range(sims):
        refused = False
        for law in laws:
            rs = [r for r in state if r[0] == law]
            se = np.array([r[2] for r in rs]); p = np.array([r[3] for r in rs])
            bsd = np.array([r[4] for r in rs])
            sh = rng.standard_normal(2)
            x_se = se + bsd * (a * sh[0] + b * rng.standard_normal(len(rs)))
            x_cv = p + np.sqrt(p * (1 - p) / 4000) * (a * sh[1] + b * rng.standard_normal(len(rs)))
            cb = np.sqrt(0.95 * 0.05 / 4000)
            d_se, d_cv = np.abs(x_se - 1) / bsd, np.abs(x_cv - 0.95) / cb
            conf_se, conf_cv = d_se > Z2, d_cv > Z2
            r_se, r_cv, r_bsd = x_se.copy(), x_cv.copy(), bsd.copy()
            zone = np.any((d_se > Z1) & ~conf_se) or np.any((d_cv > Z1) & ~conf_cv)
            if zone:
                e = rng.standard_normal(2)
                y_se = se + bsd / np.sqrt(3) * (a * e[0] + b * rng.standard_normal(len(rs)))
                y_cv = p + np.sqrt(p * (1 - p) / 12000) * (a * e[1] + b * rng.standard_normal(len(rs)))
                p_se, p_cv = (x_se + 3 * y_se) / 4, (x_cv + 3 * y_cv) / 4
                cb2 = np.sqrt(0.95 * 0.05 / 16000)
                n_se = ~conf_se & (np.abs(p_se - 1) / (bsd / 2) > Z2)
                n_cv = ~conf_cv & (np.abs(p_cv - 0.95) / cb2 > Z2)
                r_se = np.where(conf_se, x_se, p_se); r_cv = np.where(conf_cv, x_cv, p_cv)
                r_bsd = np.where(conf_se, bsd, bsd / 2)
                conf_se, conf_cv = conf_se | n_se, conf_cv | n_cv
            if rule == "old":
                bad = np.any(conf_se) or np.any(conf_cv)
            else:
                anti = (conf_se & (r_se < 1)) | (conf_cv & (r_cv < 0.95))
                suspect = (conf_se | conf_cv) & (r_se - Z99 * r_bsd > 1.07)
                bad = np.any(anti) or np.any(suspect)
            if bad:
                refuse_law[law] += 1; refused = True
        if refused:
            continue
        passed += 1
        # the run: fresh R = 4,000 draws per gated row
        n_red = 0
        for law in laws:
            rs = [r for r in state if r[0] == law]
            se = np.array([r[2] for r in rs]); p = np.array([r[3] for r in rs])
            c = np.maximum(C_FLOOR, np.array([r[4] for r in rs]) ** 2 * 4000)
            sd = np.sqrt(c / R_RUN)
            sh = rng.standard_normal(2)
            x = se + sd * (a * sh[0] + b * rng.standard_normal(len(rs)))
            q = p + np.sqrt(p * (1 - p) / R_RUN) * (a * sh[1] + b * rng.standard_normal(len(rs)))
            hw_c = Z99 * np.sqrt(np.clip(q * (1 - q), 1e-9, None) / R_RUN)
            calib = (x - Z99 * sd > 0.93) & (x + Z99 * sd < 1.07) & (q - hw_c > 0.92) & (q + hw_c < 0.98)
            cons = ~calib & (x - Z99 * sd > 1) & (x - Z99 * sd <= 1.07) & (q - hw_c >= 0.92)
            if rule == "old":
                cons[:] = False
            conservative_rows += cons.sum()
            n_red += np.sum(~calib & ~cons)
        red_given_pass += n_red > 0
    P = passed / sims
    return P, {lw: v / sims for lw, v in refuse_law.items()}, \
        (red_given_pass / passed if passed else float("nan")), \
        (conservative_rows / passed if passed else float("nan"))


def designed(r_run=R_RUN):
    sd = np.sqrt(C_FLOOR / r_run)
    print(f"conservative reading at R = {r_run:,}, c = 0.572 (SE-ratio SD {sd:.4f}), coverage at 0.95:")
    for t in (1.00, 1.02, 1.03, 1.05, 1.07, 1.10, 1.12):
        lo, hi = 0.93 + Z99 * sd, 1.07 - Z99 * sd
        p_cal = norm.cdf((hi - t) / sd) - norm.cdf((lo - t) / sd)
        p_cons = norm.cdf((1.07 + Z99 * sd - t) / sd) - norm.cdf((max(hi, 1 + Z99 * sd) - t) / sd)
        print(f"  true SE ratio {t:.2f}: calibrated {p_cal:.3f}, conservative {p_cons:.3f}, "
              f"red {1 - p_cal - p_cons:.3f}")


def main():
    if len(sys.argv) > 2 and sys.argv[1] == "--run-r":
        designed(int(sys.argv[2]))
        return
    sims = int(sys.argv[1]) if len(sys.argv) > 1 else 20000
    designed()
    old, rev = state_2000(), state_revised()
    print("revised truth state, rows off nominal (law, row, SE ratio, coverage, pilot SD at 4,000):")
    for r in rev:
        if abs(r[2] - 1) > 0.015 or abs(r[3] - 0.95) > 0.004:
            print(f"  {r[0]:6s} {r[1]:8s} {r[2]:.3f} {r[3]:.4f} {r[4]:.4f}")

    def half(st):
        return [(lw, k, 1 + (se - 1) / 2, 0.95 + (p - 0.95) / 2, bsd) for lw, k, se, p, bsd in st]

    def nominal(st):
        return [(lw, k, 1.0, 0.95, bsd) for lw, k, se, p, bsd in st]

    rng = np.random.default_rng(20261130)
    cases = [("old rule, S at n = 2000", "old", old), ("revised rule, S at n = 8000", "revised", rev),
             ("revised rule, S at n = 8000 excluded", "revised", [r for r in rev if r[0] != "S8000"])]
    for title, rule, st in cases:
        print(title)
        for name, s in (("nominal", nominal(st)), ("central", st), ("half", half(st))):
            for rho in (0.0, 0.5):
                P, by, red, ncons = simulate(s, rho, rule, rng, sims)
                print(f"  {name:8s} rho={rho}: P(ready passes) {P:.3f}; refused by law "
                      + ", ".join(f"{k} {v:.3f}" for k, v in by.items())
                      + f"; given a pass: P(some red row at the run) {red:.3f}, "
                        f"conservative rows {ncons:.2f}")


if __name__ == "__main__":
    main()
