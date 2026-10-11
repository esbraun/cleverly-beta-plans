"""Two-piece prediction on law M (KAPPA = 2): remaining drift = T_g - T_Y, where
T_g = E[(m0 - m1 - e0) rho] (the eq. (21) term, rho = (pi0 - pi_d)/pi_d) and
T_Y = E[ pi0/E[pi0|W1] * E[rho|W1] * (m0 - m1) ] - E[E[pi0/E[pi0|W1] * E[rho|W1] * (m0-m1)]]...  (the
D_Y equation's population share; m1 depends on W1 only, so r_M and gamma_M condition on W1).
Both are linear in delta. Printed per arm, with the arm SDs measured in sim 1 at n = 1000."""
import sys
sys.argv = ["x", "none"]
import numpy as np
from scipy.special import expit, logit
import _lra_mar_sim as s
s.init()
x, wt = s._gh(60)
rng = np.random.default_rng(5)
N = 400_000
w1, w2 = rng.standard_normal(N), rng.standard_normal(N)
for arm in (1.0, 0.0):
    m0 = s.q0(arm, w1, w2)
    m1 = expit(s.BQ_LIM[0] + s.BQ_LIM[1] * arm + s.BQ_LIM[2] * w1)
    F = m0 - m1
    e0 = s.e0_arm(s.BQ_LIM, arm, w1, w2)
    p0 = s.pi0(arm, w1, w2)
    W2g = x[None, :] + 0 * w1[:, None]
    W1g = w1[:, None] + 0 * x[None, :]
    p0g = s.pi0(arm, W1g, W2g)
    Ep0 = (p0g * wt).sum(1)
    out = []
    for n in (1000, 4000, 16000):
        d = s.KAPPA * n ** (-1 / 3)
        pd_ = expit(logit(p0) + d * w2)
        rho = (p0 - pd_) / pd_
        rhog = (p0g - expit(logit(p0g) + d * W2g)) / expit(logit(p0g) + d * W2g)
        Erho = (rhog * wt).sum(1)
        Tg = np.mean((F - e0) * rho)
        TY = np.mean(p0 / Ep0 * Erho * F)
        out.append((n, round(Tg, 5), round(TY, 5), round(Tg - TY, 5)))
    print("arm", arm, "(n, T_g, T_Y, T_g - T_Y):", out)
