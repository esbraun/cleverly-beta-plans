"""Predicted mirror term (Diaz & van der Laan 2017, m1 = m0 branch) on law M of _lra_mar_sim.py.

Outcome learner: correct GLM + logit offset KAPPA n^(-1/3) (2 W1 + W2)/sqrt(5) (perpendicular to Q0's
index -W1 + 2 W2). Missingness learner: GLM on (A, W1) -- wrong. Term for arm a:
    T_a = E[(m0 - m_delta)(a, W) * (rho - E[rho | m0(a, W)])],  rho = (pi0 - pi1)/pi1.
"""
import sys
sys.argv = ["x", "none"]
import numpy as np
from scipy.special import expit, logit
import _lra_mar_sim as s

s.init()
d = s.draw(1_000_000, 777)
b_pi = s._logistic(np.column_stack([d.A.to_numpy(), d.W1.to_numpy()]), d.Delta.to_numpy())
print("pi wrong limit", b_pi.round(4))
qdir = np.array([-1.0, 2.0]) / np.sqrt(5.0)
pdir = np.array([2.0, 1.0]) / np.sqrt(5.0)
x, wt = s._gh(40)
rng = np.random.default_rng(3)
N = 200_000
w1, w2 = rng.standard_normal(N), rng.standard_normal(N)
u = w1 * qdir[0] + w2 * qdir[1]
for arm in (1.0, 0.0):
    W1 = u[:, None] * qdir[0] + x[None, :] * pdir[0]
    W2 = u[:, None] * qdir[1] + x[None, :] * pdir[1]
    p0g = s.pi0(arm, W1, W2)
    p1g = expit(b_pi[0] + b_pi[1] * arm + b_pi[2] * W1)
    cond = (((p0g - p1g) / p1g) * wt[None, :]).sum(axis=1)
    p0 = s.pi0(arm, w1, w2)
    p1 = expit(b_pi[0] + b_pi[1] * arm + b_pi[2] * w1)
    h = (p0 - p1) / p1 - cond
    m0 = s.q0(arm, w1, w2)
    for kappa in (2.0, 3.0):
        out = []
        for n in (1000, 4000, 16000):
            dl = kappa * n ** (-1 / 3)
            md = expit(logit(m0) + dl * (w1 * pdir[0] + w2 * pdir[1]))
            out.append(round(float(np.mean((m0 - md) * h)), 5))
        print("arm", arm, "kappa", kappa, "terms n=1k,4k,16k", out, "L2(h)", np.sqrt(np.mean(h**2)).round(4))
