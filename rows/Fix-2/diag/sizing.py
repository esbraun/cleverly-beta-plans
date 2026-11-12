"""Arm-pooled joint predictive sizing for coverage cells (99% CP interval inside [0.92, 0.98])."""
import math, sys, numpy as np
from scipy import stats
from scipy.optimize import brentq

def tau_bound(y, v, level=0.80):
    def q(t2):
        w = 1 / (v + t2); mu = np.sum(w * y) / np.sum(w); return np.sum(w * (y - mu) ** 2)
    crit = stats.chi2.ppf(1 - level, len(y) - 1)  # one-sided Q-profile upper bound at `level`
    t2 = 0.0 if q(0.0) <= crit else brentq(lambda t: q(t) - crit, 0.0, 1.0)
    w = 1 / (v + t2)
    return math.sqrt(t2), float(np.sum(w * y) / np.sum(w)), float(1 / math.sqrt(np.sum(w)))

def cp_ok(k, R, lo=0.92, hi=0.98):
    low = np.where(k > 0, stats.beta.ppf(0.005, k, R - k + 1), 0.0)
    up = np.where(k < R, stats.beta.ppf(0.995, k + 1, R - k), 1.0)
    return (low >= lo) & (up <= hi)

def family_pass(pilot_cov, pilot_R, R, draws=40000, seed=20261112, pooled=True):
    rng = np.random.default_rng(seed)
    y = np.asarray(pilot_cov, float); v = y * (1 - y) / np.asarray(pilot_R, float)
    if pooled and len(y) > 1:
        tau, mu, s = tau_bound(y, v)
        m = mu + s * rng.standard_normal(draws)
        shrink = tau**2 / (v + tau**2)
        plan = m[:, None] + shrink * (y - m[:, None]) + np.sqrt(v * shrink) * rng.standard_normal((draws, len(y)))
    else:
        plan = y + np.sqrt(v) * rng.standard_normal((draws, len(y)))
    plan = np.clip(plan, 0, 1)
    k = rng.binomial(R, plan)
    return float(cp_ok(k, R).all(axis=1).mean())

def size(pilot_cov, pilot_R, target=0.95, ceiling=40000, **kw):
    for R in range(400, ceiling + 1, 400):
        p = family_pass(pilot_cov, pilot_R, R, **kw)
        if p >= target: return R, p
    return None, family_pass(pilot_cov, pilot_R, ceiling, **kw)

if __name__ == '__main__':
    covs = [float(x) for x in sys.argv[1].split(',')]; Rp = int(sys.argv[2])
    print(size(covs, [Rp] * len(covs)))
