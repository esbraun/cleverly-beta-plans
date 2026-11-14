"""Sensitivity of S's sizing (size_s.out) to coverage and to the uncertainty of the predicted ratios."""
import sys
import numpy as np
sys.path.insert(0, "/home/user/cleverly-tmle")
from tests.studies.evidence.registry import Margins
from tests.studies.repeated_sizing import calibration_pass, SIZED_SHARE, wald_coverage
m = Margins()
names = ["tr c1", "tr c2", "co c1", "co c2", "rd c1", "rd c2"]
pred = np.array([1.031, 1.001, 0.993, 1.037, 1.000, 1.018])
cov_obs = np.array([0.962, 0.938, 0.955, 0.957, 0.952, 0.940])  # S coverage, 600 draws (2.1.6)
R = 14400
print("SIZED_SHARE", round(SIZED_SHARE, 4))
print("Wald coverage at predicted ratios", np.round(wald_coverage(m, pred, 0.0), 4))
p = calibration_pass(m, R, pred)
print("pass at predicted, Wald coverage", np.round(p, 4), "cell", round(p.prod(), 4), "6 cells", round(p.prod() ** 6, 4))
for i, (r, c) in enumerate(zip(pred, cov_obs)):
    pc = float(calibration_pass(m, R, np.array([r]), coverage=c)[0])
    print(f"{names[i]}: ratio {r} coverage {c}: pass {pc:.4f}")
# coverage sensitivity for the sparse cell at ratio 1.0
for c in (0.945, 0.940, 0.935, 0.930, 0.926, 0.924):
    print("ratio 1.00 coverage", c, "pass", round(float(calibration_pass(m, R, np.array([1.0]), coverage=c)[0]), 4))
# predictive: ratio ~ N(pred, sd)
rng = np.random.default_rng(1)
for sd in (0.009, 0.015, 0.025):
    draws = pred + sd * rng.standard_normal((20000, 6))
    pp = calibration_pass(m, R, draws.ravel()).reshape(draws.shape)
    print(f"predictive sd {sd}: mean row pass {np.round(pp.mean(0), 4)}, cell {pp.prod(1).mean():.4f}, "
          f"6 independent cells {np.mean(np.prod(pp.reshape(-1,6),1).reshape(-1)[:20000//1])**1:.4f}")
    # six cells: independent law-specific deviations
    cells = np.prod(pp, axis=1)
    six = np.prod(cells[: (len(cells)//6)*6].reshape(-1, 6), axis=1)
    print(f"   six cells with independent deviations: {six.mean():.4f}")
for r in (1.04, 1.045, 1.05, 1.055, 1.06):
    print("R 14400 ratio", r, "pass", round(float(calibration_pass(m, R, np.array([r]))[0]), 4))
