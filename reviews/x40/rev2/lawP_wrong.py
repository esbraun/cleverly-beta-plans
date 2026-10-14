"""X40 rev 2: power of the wrong-ratio controls on law P at tau = 3 and 5 (M8.6).

Plan: Scale(1.12, cap=u_t(H_t)) at every node ("up 12%").  The unit-ratio control with a wrong
outcome GLM (quasi-binomial on [1, A_t, W1], omitting L_t and the lagged prices) converges to the
wrong-GLM plug-in, because the intercept already solves the unit-covariate score.  Prints the truth,
the wrong plug-in limit, the bias, and the bias in units of SD(D)/sqrt(2000), with SD(D) the
spread of the doubly robust curve built from the exact ratio and the wrong regressions (a sizing
stand-in; the design test computes it exactly).
"""
import functools
import numpy as np
from scipy.stats import norm, truncnorm
print = functools.partial(print, flush=True)
UP, SD = 1.12, 1.5
def expit(x): return 1 / (1 + np.exp(-x))
def lower(l): return 4.0 + 2.0 * l
def upper(l): return 8.0 + 2.0 * l
def centre(l): return 6.0 + 2.0 * l
def tn_draw(mu, lo, hi, u):
    a, b = norm.cdf((lo - mu) / SD), norm.cdf((hi - mu) / SD)
    return mu + SD * norm.ppf(a + u * (b - a))
def tn_pdf(x, mu, lo, hi):
    z = norm.cdf((hi - mu) / SD) - norm.cdf((lo - mu) / SD)
    return np.where((x >= lo) & (x <= hi), norm.pdf((x - mu) / SD) / (SD * z), 0.0)
def policy(a, hi): return np.where(UP * a <= hi, UP * a, a)
def ratio(b, mu, lo, hi):
    shifted = np.where((b >= UP * lo) & (b < hi), tn_pdf(b / UP, mu, lo, hi) / UP, 0.0)
    held = np.where(b >= hi / UP, tn_pdf(b, mu, lo, hi), 0.0)
    return (shifted + held) / tn_pdf(b, mu, lo, hi)

def simulate(n, tau, rng, intervene):
    w = truncnorm.rvs(-2.5, 2.5, size=n, random_state=rng)
    a_prev, c_prev, l = np.full(n, 6.0), np.full(n, 6.0), np.zeros(n)
    A, L, MU, LO, HI, lag = [], [], [], [], [], np.zeros(n)
    for t in range(tau):
        l = (rng.random(n) < expit(0.3 + 0.6 * w - 0.35 * (a_prev - c_prev) + 0.8 * l)).astype(float)
        lo, hi, c = lower(l), upper(l), centre(l)
        mu = c + 0.3 * (a_prev - c_prev) + 0.3 * w
        a = tn_draw(mu, lo, hi, rng.random(n))
        if intervene:
            a = policy(a, hi)
        A.append(a); L.append(l); MU.append(mu); LO.append(lo); HI.append(hi)
        if t < tau - 1:
            lag = lag + (a - c)
        a_prev, c_prev = a, c
    py = expit(0.5 - 0.45 * (a - c) + 0.9 * l + 0.3 * w - 0.1 * lag)
    return w, A, L, MU, LO, HI, py

def qb_fit(X, y, iters=25):
    b = np.zeros(X.shape[1])
    for _ in range(iters):
        p = expit(X @ b)
        W = p * (1 - p)
        b = b + np.linalg.solve((X * W[:, None]).T @ X + 1e-9 * np.eye(X.shape[1]), X.T @ (y - p))
    return b

rng = np.random.default_rng(40_05)
for tau in (3, 5):
    _, _, _, _, _, _, py_d = simulate(2_000_000, tau, rng, intervene=True)
    truth = py_d.mean()
    n = 400_000
    w, A, L, MU, LO, HI, py = simulate(n, tau, rng, intervene=False)
    y = (rng.random(n) < py).astype(float)
    # wrong sequential regression: design [1, A_t, W1]
    def design(a): return np.column_stack([np.ones(n), a, w])
    z = y
    m_obs, m_pol = [None] * tau, [None] * tau
    for t in reversed(range(tau)):
        b = qb_fit(design(A[t]), z)
        m_obs[t] = expit(design(A[t]) @ b)
        m_pol[t] = expit(design(policy(A[t], HI[t])) @ b)
        z = m_pol[t]
    plug = m_pol[0].mean()
    # doubly robust curve with the exact ratio and the wrong regressions
    D = m_pol[0] - plug
    cum = np.ones(n)
    for t in range(tau):
        cum = cum * ratio(A[t], MU[t], LO[t], HI[t])
        nxt = y if t == tau - 1 else m_pol[t + 1]
        D = D + cum * (nxt - m_obs[t])
    sd = D.std()
    se = sd / np.sqrt(2000)
    bias = plug - truth
    print(f"tau={tau}: truth {truth:.4f}; wrong-GLM plug-in limit {plug:.4f}; bias {bias:+.4f}; "
          f"SD(D) {sd:.3f}; SE at n=2000 {se:.4f}; |bias|/SE {abs(bias)/se:.1f}; "
          f"cumulative ratio max {cum.max():.1f}, mean {cum.mean():.3f}")
