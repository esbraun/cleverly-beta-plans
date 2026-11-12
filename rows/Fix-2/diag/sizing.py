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

Z99, Z995 = stats.norm.ppf(0.99), stats.norm.ppf(0.995)
WITNESS_FLOOR = 1e-4  # SCALE_GAIN_FLOOR


def clause_threshold(g_p, R_plan, R, kind):
    """The declared formula (plan 5.2) evaluated on planning values; None means no clause."""
    s = math.sqrt(max(g_p * (1 - g_p), 1e-12)); sig_p = s / math.sqrt(R_plan); sig_R = s / math.sqrt(R)
    if kind == 'magnitude':
        m = min(0.003, g_p - Z99 * sig_p - (Z995 + Z99) * sig_R)
        return max(m, WITNESS_FLOOR)
    if kind == 'witness':
        ok = g_p - Z99 * sig_p - Z995 * sig_R >= Z99 * sig_R + WITNESS_FLOOR
        return WITNESS_FLOOR if ok else None
    return None


def clause_pass(clauses, R, draws, rng):
    """Joint pass of the paired-gain clauses: per draw, a true gain from the planning value's
    uncertainty, an observed mean gain at R, and the 99% lower limit against the threshold.
    The per-replicate gain is 0/1 (the t band is wider on every coordinate), so its SD is
    sqrt(g(1 - g)). Clause outcomes are drawn independently of the coverage draws."""
    ok = np.ones(draws, bool)
    for g_p, R_plan, kind in clauses or ():
        thr = clause_threshold(g_p, R_plan, R, kind)
        if thr is None:
            continue
        s = math.sqrt(g_p * (1 - g_p))
        g = np.clip(g_p + s / math.sqrt(R_plan) * rng.standard_normal(draws), 1e-6, 1)
        obs = g + np.sqrt(g * (1 - g) / R) * rng.standard_normal(draws)
        low = obs - Z995 * np.sqrt(np.clip(obs, 1e-6, 1) * (1 - np.clip(obs, 1e-6, 1)) / R)
        ok &= low >= thr
    return ok


def family_pass(pilot_cov, pilot_R, R, draws=40000, seed=20261112, pooled=True, clauses=None):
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
    return float((cp_ok(k, R).all(axis=1) & clause_pass(clauses, R, draws, rng)).mean())

def size(pilot_cov, pilot_R, target=0.95, ceiling=40000, **kw):
    for R in range(400, ceiling + 1, 400):
        p = family_pass(pilot_cov, pilot_R, R, **kw)
        if p >= target: return R, p
    return None, family_pass(pilot_cov, pilot_R, ceiling, **kw)

# Plan rev 3.1, 5.3: planning values. Coverages: the three red shapes post hoc, the other eight
# licensing cells guessed at 0.948 to 0.955. Gains: the red shapes' committed paired gains; the
# n = 8,000 cells a quarter of their n = 2,000 gains; the cross-fitted shapes about the in-sample
# gain; six_regimens guessed at 0.005. ordinary_binary and point_msm carry no clause.
RED = ([0.9421, 0.9458, 0.9437], [(0.009, None, 'magnitude'), (0.019, None, 'magnitude'), (0.010, None, 'magnitude')])
OTHER = ([0.948, 0.949, 0.950, 0.951, 0.952, 0.953, 0.954, 0.955],
         [(0.0023, None, 'witness'), (0.0048, None, 'witness'), (0.0025, None, 'witness'),
          (0.009, None, 'witness'), (0.010, None, 'witness'), (0.005, None, 'witness')])


def plan_table(pilot=800):
    def cl(c): return [(g, pilot, k) for g, _, k in c]
    rows = []
    red_c, red_k = RED; oth_c, oth_k = OTHER
    rows.append(('3 red shapes, pooled, cells only', size(red_c, [pilot] * 3)))
    rows.append(('3 red shapes, pooled, with clauses', size(red_c, [pilot] * 3, clauses=cl(red_k))))
    all_c = red_c + oth_c; all_k = cl(red_k) + cl(oth_k)
    rows.append(('11 cells, pooled, cells only', size(all_c, [pilot] * 11)))
    rows.append(('11 cells, pooled, with clauses', size(all_c, [pilot] * 11, clauses=all_k)))
    rows.append(('11 cells, unpooled, cells only', size(all_c, [pilot] * 11, pooled=False)))
    rows.append(('11 cells, unpooled, with clauses', size(all_c, [pilot] * 11, pooled=False, clauses=all_k)))
    return rows


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == '--plan':
        for tag, (R, p) in plan_table():
            print(f'{tag:40s} R {R}  pass {p:.3f}')
    else:
        covs = [float(x) for x in sys.argv[1].split(',')]; Rp = int(sys.argv[2])
        print(size(covs, [Rp] * len(covs)))
