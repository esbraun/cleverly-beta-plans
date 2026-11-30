"""Predictive pass probabilities of the rev-7 calibration rows (R1 plan rev 7, 5.1).

Per row: the pilot control-variate ratio r and its bootstrap SD s at P = 1,200 draws. The true
ratio is read as N(r, s^2); the control-variate ratio at R has sampling SD s sqrt(P / R); the SE
leg passes when its 99% interval lies in [0.93, 1.07]. The coverage leg reads the normal-theory
coverage 2 Phi(1.96 r_true) - 1 through the exact-interval band [0.92, 0.98]
(riesz_sizing.coverage_pass). Rows on separate laws multiply. Rows on shared draws are also
multiplied here, which is exact only under independence; the design test simulates them jointly
from the pilot's paired bootstrap (plan 5.1; review 5, n4).
"""

import numpy as np
from scipy.stats import norm

from tests.studies import riesz_sizing as S

ROWS = {
    "riesz-point": {"A-both ate": (1.0038, 0.0025), "A-both rr": (1.0054, 0.0026),
                    "D-both ate": (0.9852, 0.0046), "D-both rr": (0.9860, 0.0050)},
    "riesz-direct": {"dl_point": (0.9706, 0.0083), "dl_mar": (0.9660, 0.0095),
                     "dl_mtp": (0.9832, 0.0022), "dl_na": (0.9719, 0.0072)},
}
P = 1200
nodes, weights = np.polynomial.hermite_e.hermegauss(40)
weights = weights / weights.sum()

for study, rows in ROWS.items():
    for R in (1600, 2400, 3200, 4000, 4800, 12000):
        fam = 1.0
        parts = []
        for name, (r, s) in rows.items():
            true = r + s * nodes
            sR = s * np.sqrt(P / R)
            half = 2.576 * sR
            se_leg = norm.cdf((1.07 - half - true) / sR) - norm.cdf((0.93 + half - true) / sR)
            cov = S.coverage_pass(2 * norm.cdf(1.96 * true) - 1, R)
            p = float(np.sum(weights * se_leg * cov))
            fam *= p
            parts.append(f"{name} {p:.3f}")
        print(study, R, f"family {fam:.3f}", "; ".join(parts))
