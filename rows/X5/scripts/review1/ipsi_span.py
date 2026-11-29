# Population check: does the S4 g tilt (M_D, M_I) solve the g-score of theta_{1,0}? delta = 2.
import numpy as np
from scipy.optimize import fsolve
rng = np.random.default_rng(29112026); K = 8; d = 2.0
pw = rng.dirichlet(np.ones(K)); g = rng.uniform(.2, .8, K); g0 = np.clip(g + rng.uniform(-.2, .2, K), .05, .95)
q1 = rng.uniform(-.3, .3, K); q2 = rng.uniform(-.3, .3, K)          # q1 = ubar(1)-ubar(0), q2 = E[u(M,1)-u(M,0)|W]
ex = lambda x: 1 / (1 + np.exp(-x)); lg = lambda p: np.log(p / (1 - p))
def cols(gg, which):
    D = d * gg + 1 - gg
    return {"S4": [-d * q2 / D**2, d * (q2 - q1) / D**2], "plan": [q1, d * q1 / D**2, d * q2 / D**2]}[which]
for which in ("S4", "plan"):
    k = len(cols(g0, which))
    def eqs(gam):
        gg = g0.copy()
        for _ in range(200):   # fixed point: covariates read the tilted g
            gg = ex(lg(g0) + sum(c * x for c, x in zip(gam, cols(gg, which))))
        return [np.sum(pw * c * (g - gg)) for c in cols(gg, which)], gg
    gam = fsolve(lambda x: eqs(x)[0], np.zeros(k), xtol=1e-14); sc, gg = eqs(gam)
    D = d * gg + 1 - gg
    print(f"{which:4s} tilt: own scores max |.| {max(map(abs, sc)):.1e}; g-score theta_10 E[q1(A-g~)] = {np.sum(pw*q1*(g-gg)):+.2e}; "
          f"theta_1d {np.sum(pw*d*q1/D**2*(g-gg)):+.2e}; theta_2d {np.sum(pw*d*q2/D**2*(g-gg)):+.2e}")
