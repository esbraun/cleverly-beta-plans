"""X6 plan rev 3, N1: predictive sizing of part (a)'s ship rule and support readings.

Inputs (first quartile, base law; plan 2.1.6):
- registered IC SE ratio (early-time.csv, 7,586 fits; Monte Carlo SD ratio / sqrt(2 * 7,585));
- mean S/IC SE ratio from b1_weights_read.out (600 draws; Monte Carlo SD at most 0.0043);
- coverage on the shipped scale pooled over b1_read.out (1,037 draws, where S = max at the first
  quartile) and b1_weights_read.out (600 draws): IC from both runs (RDs also from the registered
  run, identity scale in all three); S = IC + the pooled paired difference S - IC.
Held-out cells (V1, V2, V3, V4, V6, V7) add a law-to-law SD L to the IC ratio, 0.01 to the S/IC
ratio, and 0.23 L to both coverages (the Wald slope of coverage in the SE ratio at 0.95).
Rows are independent across rows and cells.  Per draw of the truths, a row's pass probability is
repeated_sizing.calibration_pass at the drawn ratio and coverage.
"""
import sys
import numpy as np
from scipy.stats import norm
sys.path.insert(0, "/home/user/cleverly-tmle")
from tests.studies.evidence.registry import Margins
from tests.studies.repeated_sizing import calibration_pass, SIZED_SHARE

m = Margins()
rng = np.random.default_rng(20261113)
rows = ["treated c1", "treated c2", "control c1", "control c2", "rd c1", "rd c2"]
ic_ratio = np.array([0.998, 0.924, 0.962, 1.005, 0.976, 0.965])
s_over_ic = np.array([1.033, 1.083, 1.032, 1.032, 1.024, 1.055])
b1 = np.array([[0.959, 0.968], [0.889, 0.920], [0.927, 0.942], [0.945, 0.950], [0.927, 0.933], [0.908, 0.925]])
w6 = np.array([[0.948, 0.962], [0.913, 0.938], [0.933, 0.955], [0.952, 0.957], [0.937, 0.952], [0.918, 0.940]])
reg_cov = np.array([np.nan, np.nan, np.nan, np.nan, 0.931, 0.924])
n_b1, n_w = 1037, 600
ic_cov = (n_b1 * b1[:, 0] + n_w * w6[:, 0]) / (n_b1 + n_w)
n_cov = np.full(6, n_b1 + n_w, float)
for i in (4, 5):
    ic_cov[i] = (7586 * reg_cov[i] + n_b1 * b1[i, 0] + n_w * w6[i, 0]) / (7586 + n_b1 + n_w)
    n_cov[i] = 7586 + n_b1 + n_w
delta = (n_b1 * (b1[:, 1] - b1[:, 0]) + n_w * (w6[:, 1] - w6[:, 0])) / (n_b1 + n_w)
s_cov = ic_cov + delta
print("pooled coverage, IC:", dict(zip(rows, np.round(ic_cov, 3))))
print("pooled coverage, S :", dict(zip(rows, np.round(s_cov, 3))))
print("predicted S SE ratio:", dict(zip(rows, np.round(ic_ratio * s_over_ic, 3))))
sd_ic = ic_ratio / np.sqrt(2 * 7585)
sd_k = 0.0043
sd_cic = np.sqrt(ic_cov * (1 - ic_cov) / n_cov)
sd_delta = np.sqrt(np.abs(delta) / (n_b1 + n_w))


def truths(draws, law):
    e = rng.standard_normal((draws, 6))
    r_ic = ic_ratio + np.sqrt(sd_ic ** 2 + law ** 2) * e
    k = s_over_ic + np.sqrt(sd_k ** 2 + (0.01 if law > 0 else 0.0) ** 2) * rng.standard_normal((draws, 6))
    r_s = r_ic * k
    shift = 0.23 * (r_ic - ic_ratio)
    c_ic = ic_cov + sd_cic * rng.standard_normal((draws, 6)) + shift
    c_s = np.maximum(c_ic + delta + sd_delta * rng.standard_normal((draws, 6)), c_ic) + 0.23 * (r_s - r_ic - (ic_ratio * s_over_ic - ic_ratio))
    return r_ic, r_s, np.clip(c_ic, 0.5, 0.999), np.clip(c_s, 0.5, 0.999)


def p_pass(R, r, c):
    return calibration_pass(m, R, r.ravel(), coverage=None).reshape(r.shape) if c is None else \
        np.vectorize(lambda rr, cc: float(calibration_pass(m, R, np.array([rr]), coverage=cc)[0]))(r, c)


def demonstrably_above(R, r, c):
    """P(the 99% SE-ratio interval lies above 1.07, or the coverage interval above 0.98)."""
    z = norm.ppf(0.995)
    sd_r = r / np.sqrt(2 * (R - 1))
    p_r = 1 - norm.cdf((1.07 * 1.0 + z * sd_r - r) / sd_r)
    sd_c = np.sqrt(c * (1 - c) / R)
    p_c = 1 - norm.cdf((0.98 + z * sd_c - c) / sd_c)
    return 1 - (1 - p_r) * (1 - p_c)


DRAWS = 1500
print("\n(1) rev 2's paired rule on six cells: P(every row IC passes, S passes) and P(some row IC fails, S passes)")
print("    law-to-law SD L: 0 for a base-law cell; the six cells take L")
for L in (0.0, 0.015, 0.025):
    for R in (4000, 14400, 30000, 50000):
        r_ic, r_s, c_ic, c_s = truths(DRAWS * 6, L)
        pi, ps = p_pass(R, r_ic, c_ic), p_pass(R, r_s, c_s)
        cond1 = np.prod(1 - pi * (1 - ps), axis=1).reshape(DRAWS, 6).prod(axis=1)
        cond2 = 1 - np.prod(1 - (1 - pi) * ps, axis=1).reshape(DRAWS, 6).prod(axis=1)
        print(f"    L {L:.3f} R {R:6d}: condition (1) {cond1.mean():.3f}, (2) {cond2.mean():.3f}, both >= {np.mean(cond1 * cond2):.3f}")

print("\n(2) rev 3's harm clause: P(no first-quartile row of six cells has S demonstrably above the band)")
for L in (0.0, 0.015, 0.025):
    for R in (3600,):
        r_ic, r_s, c_ic, c_s = truths(DRAWS * 6, L)
        h = 1 - demonstrably_above(R, r_s, c_s)
        fam = h.prod(axis=1).reshape(DRAWS, 6).prod(axis=1)
        inside = ((r_s < 1.07) & (c_s < 0.98)).all(axis=1).reshape(DRAWS, 6).all(axis=1)
        print(f"    L {L:.3f} R {R}: pass {fam.mean():.4f}; given every true S row inside the band {fam[inside].mean():.4f} "
              f"(share of truths inside {inside.mean():.3f})")

print("\n(3) benefit clause at treated cause 2 alone, one base cell: paired 99% interval of the coverage-error gain above 0")
for R in (3600,):
    d, sd = delta[1], np.sqrt(delta[1] / R)
    print(f"    R {R}: gain {d:.3f}, SE {sd:.4f}, P(interval above 0) {1 - norm.cdf((norm.ppf(0.995) * sd - d) / sd):.4f}")

print("\n(4) mutation powers of the harm clause (one base cell, R = 3,600)")
for mult in (1.3, 2.0):
    r_mut = ic_ratio * np.maximum(s_over_ic, np.sqrt(mult) * s_over_ic / 1.0)
    p = 1 - np.prod(1 - demonstrably_above(3600, r_mut, np.minimum(s_cov + 0.02, 0.995)))
    print(f"    PV x {mult}: S ratios {np.round(r_mut, 3)}, P(harm clause fires) {p:.4f}")

print("\n(5) support readings sized at target (guide: ratio 1, coverage 0.95; family of 36 rows >= 0.95, cell >= 0.90)")
for R in range(2000, 8001, 400):
    p = float(calibration_pass(m, R, np.array([1.0]))[0])
    if p ** 36 >= 0.95 and p ** 6 >= 0.90:
        print(f"    R = {R}: row {p:.5f}, cell (6 rows) {p ** 6:.4f}, family (36 rows) {p ** 36:.4f}")
        R_target = R
        break

print(f"\n(6) at R = {R_target}: predictive pass probability of each first-quartile row, base cell")
r_ic, r_s, c_ic, c_s = truths(4000, 0.0)
print("    IC:", dict(zip(rows, np.round(p_pass(R_target, r_ic, c_ic).mean(0), 3))))
print("    S :", dict(zip(rows, np.round(p_pass(R_target, r_s, c_s).mean(0), 3))))

print("\n(7) regenerated continuous-time-survival under S, calibration cell both_rd (RD cause 1 at 1.12), R = 7,586")
r = 1.004 * 1.004 + np.sqrt((1.004 / np.sqrt(2 * 7585)) ** 2 + 0.0043 ** 2) * rng.standard_normal(4000)
print(f"    predicted S ratio 1.008, coverage 0.945: pass {np.mean(p_pass(7586, r, np.full(r.shape, 0.945))):.3f}")
