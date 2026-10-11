"""X24 redesign candidate: clustered_dgp(family="gaussian") mean and propensity plus size terms.

ATE(N) = 1 + gamma s(N), so ATE_I - ATE_C = gamma Cov(N, s(N)) / E N = gamma sqrt(24) / 10.
Same pilot rule: 200 draws, J = 200, stacked ATE, delta = 0.5.
"""
import sys, time, warnings
import numpy as np, pandas as pd
from sklearn.linear_model import LinearRegression
from scipy.special import expit
from cleverly.estimators import TMLE
from tests.conftest import OracleTreatment
warnings.simplefilter("ignore")

class Law:
    @staticmethod
    def propensity(x):
        return expit(0.3 * x[:, 0] + 0.6 * x[:, 1])

def draw(J, rng, delta, gamma):
    n = rng.integers(2, 19, size=J); c = np.repeat(np.arange(J), n); r = c.size
    w1 = rng.normal(size=r); w2 = rng.normal(size=r); w3 = rng.normal(size=J)[c]
    s = (n[c] - 10.0) / np.sqrt(24.0)
    a = rng.binomial(1, expit(0.3 * w1 + 0.6 * w2)).astype(float)
    y = 1 + a + 0.8 * w1 + 0.5 * w2 + 1.5 * w3 + 2.0 * a * w3 + delta * s + gamma * a * s + rng.normal(size=r)
    return pd.DataFrame(dict(Y=y, A=a, W1=w1, W2=w2, cluster=c))

delta = 0.5; J = int(sys.argv[1]) if len(sys.argv) > 1 else 200
for gamma in (0.5, 1.0, 1.5, 2.0):
    rng = np.random.default_rng([20261012, int(gamma * 100)]); pts = []; ses = []; t = time.time()
    for _ in range(200):
        e = TMLE(outcome_learner=LinearRegression(), treatment_learner=OracleTreatment(Law()), cross_fit=True,
                 n_folds=5, estimands=("ate",), simultaneous=False, g_bounds=(1e-9, 1 - 1e-9), random_state=0,
                 q_bounds=(-40.0, 40.0)).fit(draw(J, rng, delta, gamma), outcome="Y", treatment="A",
                 covariates=["W1", "W2"], id="cluster").single()["ate"]
        pts.append(e.psi); ses.append(e.plugin_std_error)
    sd = np.std(pts, ddof=1); ai = 1 + gamma * np.sqrt(24) / 10 * 0 ; gap = gamma * np.sqrt(24) / 10
    print(f"J={J} gamma={gamma} gap={gap:.4f} sd={sd:.4f} gap/sd={gap/sd:.2f} meanse/sd={np.mean(ses)/sd:.3f} mean={np.mean(pts):.4f} t={time.time()-t:.0f}s", flush=True)
