"""F20 planning probe: limits of the separately targeted stack on the MAR finite law.

Limit of a TMLE with limiting nuisances (Qbar', g', pi') whose fluctuation solves its score:
psi_lim = psi0 - R2 where the exact remainder is given by each parent's formula.
Natural course: psi_nc_lim - psi0 = E0[(1 - pi0/pi') (m' - m0)] with m' the limit of the
*targeted* m.  For a planning bound we use the standard remainder at the untargeted limit
(first order, as the parent studies' design notes do).
"""

import numpy as np

from tests import discrete_law_mar as m
from tests.studies.missing_outcome_study_helpers import WRONG_PI, WRONG_Q

PW, G, PI, Q = m.P_W, m.G, m.PI, m.Q
GA = np.column_stack([1 - G, G])  # P(A=a|W) indexed [w, a]


def nc_bias(q, pi):
    # E0[(1 - pi0/pi')(q' - q0)] over the joint law of (W, A)
    return float((PW[:, None] * GA * (1 - PI / pi) * (q - Q)).sum())


def arm_bias(q, g, pi, a):
    ga = np.column_stack([1 - g, g])
    return float((PW * (1 - GA[:, a] * PI[:, a] / (ga[:, a] * pi[:, a])) * (q[:, a] - Q[:, a])).sum())


o = float(m.functional(m.PROBS, "ey_obs"))
z = float(m.functional(m.PROBS, "ey0"))
print("truth ey_obs", o, "ey0", z, "par", o - z, "paf", 1 - z / o)
wrong_g = np.array([0.70, 0.30, 0.70])
for label, q, g, pi in [
    ("outcome_correct", Q, wrong_g, WRONG_PI),
    ("mechanisms_correct", WRONG_Q, G, PI),
    ("response_wrong_g_right", WRONG_Q, G, WRONG_PI),
    ("both_wrong", WRONG_Q, wrong_g, WRONG_PI),
]:
    bn = nc_bias(q, pi)
    b0 = arm_bias(q, g, pi, 0)
    print(f"{label:24s} nc {bn:+.4f} arm0 {b0:+.4f} par {bn - b0:+.4f}")

# product-only: g' pi' = g pi at arm 0 but pi' wrong.  Choose g'(0|w) then pi'(w,0)=g(0|w)pi(w,0)/g'(0|w).
g0_alt = np.array([0.80, 0.55, 0.95])  # P'(A=0|W)
pi_alt = PI.copy()
pi_alt[:, 0] = (1 - G) * PI[:, 0] / g0_alt
pi_alt[:, 1] = WRONG_PI[:, 1]
assert np.all(pi_alt <= 1) and np.all(pi_alt > 0), pi_alt
g_alt = 1 - g0_alt
bn = nc_bias(WRONG_Q, pi_alt)
b0 = arm_bias(WRONG_Q, g_alt, pi_alt, 0)
print("product_only pi'", pi_alt.round(3).tolist(), f"nc {bn:+.4f} arm0 {b0:+.4e} par {bn - b0:+.4f}")

cc_obs = float(m.observed_only_functional(m.PROBS, "ey_obs"))
cc_0 = float(m.observed_only_functional(m.PROBS, "ey0"))
print("complete-case ey_obs", cc_obs, "ey0", cc_0, "par", cc_obs - cc_0, "disp", (cc_obs - cc_0) - (o - z))
print("complete-case paf", 1 - cc_0 / cc_obs, "disp", (1 - cc_0 / cc_obs) - (1 - z / o))
print("sd par n2000", np.sqrt(0.45371511111111107 / 2000))
