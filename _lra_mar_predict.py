import sys
sys.argv = ["x", "none"]
import numpy as np
from scipy.special import expit, logit
import _lra_mar_sim as s
s.init()
rng = np.random.default_rng(1)
N = 1_000_000
w1, w2 = rng.standard_normal(N), rng.standard_normal(N)
for arm in (1.0, 0.0):
    f = s.q0(arm, w1, w2) - expit(s.BQ_LIM[0] + s.BQ_LIM[1] * arm + s.BQ_LIM[2] * w1) - s.e0_arm(s.BQ_LIM, arm, w1, w2)
    p0 = s.pi0(arm, w1, w2)
    print("arm", arm, "L2(f)", np.sqrt(np.mean(f**2)).round(4), "E[f]", np.mean(f).round(5))
    for n in (1000, 4000, 16000):
        dlt = n ** (-1 / 3)
        pd_ = expit(logit(p0) + dlt * w2)
        print("   n", n, "term", np.mean(f * (p0 - pd_) / pd_).round(5))
