"""Design review X46: the project-memory arm-pooled predictive rule, applied literally.

Arm j's true SE ratio = m + e + u_j, e ~ N(0, var(m_hat)) shared, u_j ~ N(0, tau^2), tau at its
80% upper bound (Q-profile).  Arms: the seven distinct calibration cells (D-LTMLE and D-SDR are
the same numbers to 1e-4 and move together, so each D pair is one arm counted once in the family).
Bias per cell: N(reading, mcse^2), cell specific.  Family = E[prod_j P_j].  Smallest multiple of
400 with family >= 0.95.
"""

import sys

import numpy as np
from scipy.optimize import brentq
from scipy.stats import chi2, norm

sys.path.insert(0, "/home/claude/cleverly-tmle")
from tests.studies.canonical_full_refit_bootstrap import calibration_pass_probability  # noqa: E402
from tests.unit import test_longitudinal_repeated_crossfit_design as d  # noqa: E402
from tests.studies import longitudinal_repeated_crossfit_properties as p  # noqa: E402

labels = ["d_ltmle_static", "d_ltmle_dynamic", "i_contrast_x2", "i_contrast_x0_5",
          "s_contrast_h2", "c_static", "m_duration"]
r, s, b, bm = [], [], [], []
for label in labels:
    fit_set, scenario, name = p.CALIBRATION[label]
    row = d.probe(d.SETS[scenario], scenario, name)
    r.append(row.se_ratio); s.append(d.ratio_mcse(row)); b.append(row.standardized_bias); bm.append(row.mcse)
r, s, b, bm = map(np.array, (r, s, b, bm))
k = len(r)


def Q(tau):
    w = 1 / (s**2 + tau**2)
    m = np.sum(w * r) / np.sum(w)
    return float(np.sum(w * (r - m) ** 2)), m, 1 / np.sum(w)


q0, m0, v0 = Q(0.0)
print(f"arms={k} Q(0)={q0:.3f} df={k-1} p={1-chi2.cdf(q0, k-1):.3f} m_hat(tau=0)={m0:.4f} se={np.sqrt(v0):.4f}")
target = chi2.ppf(0.10, k - 1)
tau80 = 0.0 if q0 <= target else brentq(lambda t: Q(t)[0] - target, 0.0, 1.0)
q, m, v = Q(tau80)
print(f"tau 80% upper bound={tau80:.4f} m_hat={m:.4f} se(m_hat)={np.sqrt(v):.4f}")


def cal(bias, ratio, R):
    crit = float(norm.ppf(0.975)) * ratio
    cov = float(norm.cdf(crit - bias) - norm.cdf(-crit - bias))
    return calibration_pass_probability(R, true_se_ratio=ratio, coverage=cov)


rng = np.random.default_rng(4646)
M = 4000
e = rng.normal(0, np.sqrt(v), M)
u = rng.normal(0, tau80, (M, k))
bias = rng.normal(b, bm, (M, k))
ratio = m + e[:, None] + u
for R in range(4000, 16001, 400):
    probs = np.array([[cal(abs(bias[i, j]), ratio[i, j], R) for j in range(k)] for i in range(M)])
    fam = probs.prod(axis=1).mean()
    if R % 2000 == 0 or fam >= 0.95:
        print(f"R={R} family={fam:.4f} per-cell=" + " ".join(f"{x:.3f}" for x in probs.mean(axis=0)))
    if fam >= 0.95:
        print(f"smallest multiple of 400 with family >= 0.95: {R}")
        break
