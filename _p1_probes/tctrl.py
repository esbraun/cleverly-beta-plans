"""Re-review: can the ep-cate T-learner control (ISE ratio vs oracle_dr > 2) fail with a spline-GLM nuisance? d3_complex, moderate, n=4000."""
import numpy as np
from scipy.special import expit
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import SplineTransformer
from sklearn.linear_model import LinearRegression
rng = np.random.default_rng(42)
def cosb(W, k):
    cols = [np.ones(len(W))]
    for c in range(W.shape[1]):
        cols += [np.sqrt(2) * np.cos(j * np.pi * (W[:, c] + 1) / 2) for j in range(1, k + 1)]
    return np.column_stack(cols)
mu0f = lambda W: (W / 2 + np.sin(5 * W) + 1 / (W + 1.2)).sum(1)
thf = lambda W: 1 + (W + np.sin(5 * W)).sum(1)
Wt = rng.uniform(-1, 1, (20000, 3)); tht = thf(Wt); Ft = cosb(Wt, 5)
ratios = []
for rep in range(40):
    n = 4000
    W = rng.uniform(-1, 1, (n, 3)); pi = expit(W.sum(1) / 3); A = rng.binomial(1, pi)
    e = np.clip(rng.normal(0, 2, n), -8, 8)
    Y = mu0f(W) + A * thf(W) + e
    preds = {}
    for a in (0, 1):
        m = make_pipeline(SplineTransformer(n_knots=5, degree=3), LinearRegression()).fit(W[A == a], Y[A == a])
        preds[a] = m.predict(Wt)
    ise_t = np.mean((preds[1] - preds[0] - tht) ** 2)
    m1 = mu0f(W) + thf(W); m0 = mu0f(W)
    D = (2 * A - 1) / np.where(A == 1, pi, 1 - pi) * (Y - np.where(A == 1, m1, m0)) + thf(W)
    F = cosb(W, 5); b = np.linalg.lstsq(F, D, rcond=None)[0]
    ise_o = np.mean((Ft @ b - tht) ** 2)
    ratios.append(np.log(ise_t / ise_o))
r = np.array(ratios)
print(f"mean log(ISE_T / ISE_oracle_dr) = {r.mean():.3f} (ratio {np.exp(r.mean()):.2f}), SD {r.std(ddof=1):.3f}, 40 reps; control needs 99% lower bound > log 2 = 0.693")
