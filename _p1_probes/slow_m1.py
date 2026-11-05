"""Rev 2.1 probe (review 2, m1/m2): slow_both ladder with the shipped Method 1 (logistic
fluctuation on the logit scale, exact arm sum, solved by Newton), and the IPW control.
Run: python -I slow_m1.py"""
import sys
import numpy as np
from scipy import stats
from scipy.special import expit, logit
sys.argv = ["x", "none"]
exec(open("probes.py").read().split('if __name__ == "__main__" and sys.argv[1] not in')[0])
W, lp, lm, r = obs_law(2_000_000, seed=5)
pi1 = expit(lp); mu = lambda a: expit(lm(a))
A = r.binomial(1, pi1); Y = r.binomial(1, mu(A))
F = np.column_stack([np.ones(len(A)), W[:, 0], W[:, 2]])
M, beta0, ic = projection_parts(W, pi1, mu, A, Y, F)
sd = ic.std(0); N = len(A)
h = W[:, 0] ** 2 - 1 / 3 + W[:, 0] * W[:, 2]
c = 5.0
def method1(pin, mun):
    g = np.zeros(F.shape[1])
    for _ in range(50):
        grad = np.zeros(F.shape[1]); H = np.zeros((F.shape[1],) * 2)
        for a, p0, pn in ((1, pi1, pin), (0, 1 - pi1, 1 - pin)):
            s = 2 * a - 1; w = p0 / pn
            m = expit(logit(mun(a)) + s * F @ g)
            grad += F.T @ (w * s * (mu(a) - m)) / N
            H += (F * (w * m * (1 - m))[:, None]).T @ F / N
        step = np.linalg.solve(H, grad); g += step
        if np.abs(step).max() < 1e-12: break
    t = expit(logit(mun(1)) + F @ g) - expit(logit(mun(0)) - F @ g)
    return np.linalg.solve(M, F.T @ t / N)
hw = stats.norm.ppf(0.995) / np.sqrt(2400); hwc = stats.norm.ppf(0.995) / np.sqrt(500)
for n in (1000, 4000, 16000):
    off = c * n ** (-1 / 3)
    pin = expit(lp + off * h)
    mun = lambda a: expit(lm(a) + off * a * (h + W[:, 0]))
    se = sd / np.sqrt(n)
    bep = (method1(pin, mun) - beta0) / se
    bt = (np.linalg.solve(M, F.T @ (mun(1) - mun(0)) / N) - beta0) / se
    t = pi1 / pin * mu(1) - (1 - pi1) / (1 - pin) * mu(0)
    bipw = (np.linalg.solve(M, F.T @ t / N) - beta0) / se
    worst = np.abs(bep).max()
    p_in = stats.norm.cdf((0.25 - hw - worst) * np.sqrt(2400)) - stats.norm.cdf((-0.25 + hw - worst) * np.sqrt(2400))
    wi = np.abs(bipw).max()
    p_ipw = 1 - (stats.norm.cdf((0.25 - hwc - wi) * np.sqrt(500)) - stats.norm.cdf((-0.25 + hwc - wi) * np.sqrt(500)))
    print(f"n={n}: Method-1 EP bias/SD={np.round(bep, 4)} P(worst inside +-0.25, R=2400)={p_in:.3f} | T bias/SD={np.round(bt, 3)} | IPW bias/SD={np.round(bipw, 3)} P(IPW control outside +-0.25, R=500)={p_ipw:.3f}")
