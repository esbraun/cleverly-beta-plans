"""Rev 5 rule laws: the exact half-space value integral and the latent each estimand carries.

Review 4 m2 and m3; plan 3.2 (`rule_law_value`), 4 test 10 and 5.1. numpy and scipy only.
Run: python rule_laws_rev5.py > rule_laws_rev5.txt.

Rule laws. Outcome logit -0.4 + t a W1 + 0.5 W1 + 0.3 W2 + 0.5 V + (c + m a) u + delta s(N)
+ gamma a s(N), with (W1, W2, V) independent standard normals for a row (V shared in the cluster),
u ~ N(0, 1) the cluster latent, s(N) = (N - 10) / sqrt(24), delta = 1, gamma = -3, sizes 10
(equal) or uniform on 2..18 (unequal, row-weighted). t = 4 on the rule laws of rev 4 and t = -4 on
the anti-aligned laws of rev 5; (c, m) = (-4, 8) strong, (3, 0) weak.

1. Exact value. With h_a(x) = E_u expit(x + (c + m a) u) and x_a = lin_a(W) + delta s + gamma a s,
   a rule 1{z > 0} with z = b0 + b . (W1, W2, V) has value, for each size N,
     E[h_0(x_0)] + E[h_1(x_1) P(z > 0 | x_1)] - E[h_0(x_0) P(z > 0 | x_0)],
   where (x_a, z) is bivariate normal, so P(z > 0 | x_a) is a normal CDF and each term is a 1-D
   integral in x_a of a smooth function (adaptive quadrature; h_a by 60-node Gauss-Hermite in u).
   A rule whose z is an exact multiple of x_a (zero conditional variance) is a half-line in x_a.
   Checked against a Monte Carlo of 1e7 rows (u integrated by quadrature), on the equal strong law
   (the four rules of review 4 F7, an oblique rule with a negative intercept, and on the
   anti-aligned law 1{W1 < 0}) and on the unequal strong law (rows drawn size-biased); the review's
   tensor Gauss-Hermite errors are quoted for comparison. Witness: u = 0 in place of the integral.
2. Latent carried. For each learned-rule-fit estimand, the SD over clusters of its value given u
   (equal sizes), on the strong, weak and anti-aligned strong laws, with the limit rule of each law
   (1{W1 > 0}, and 1{W1 < 0} on the anti-aligned law).
3. The declared implementation and its cost. Each term integrates z over the half-line z > 0 by
   64-node Gauss-Legendre (to 12 SD) of phi_z(z) E[h_a(x_a) | z], the inner mean by 40-node
   Gauss-Hermite in x_a given z, with h_a tabulated once per law (60-node Gauss-Hermite in u on a
   grid of 6,001 points, cubic interpolation). Its largest difference from the adaptive values of
   part 1 over every case, and its CPU time per draw of a stacked fit (five fold rules) on the
   unequal law.
"""
from __future__ import annotations

import time

import numpy as np
from scipy import integrate
from scipy.special import expit
from scipy.stats import norm

t0 = time.process_time()
XU, WU = np.polynomial.hermite_e.hermegauss(60)
WU = WU / WU.sum()
DELTA, GAMMA = 1.0, -3.0
SIZES = np.arange(2, 19)


def size_score(n):
    return (np.asarray(n, dtype=float) - 10.0) / np.sqrt(24.0)


def h(x, k, latent=True):
    x = np.asarray(x, dtype=float)
    if not latent:
        return expit(x)
    return (expit(x[..., None] + k * XU) * WU).sum(axis=-1)


def lin(a, t, s):
    """(intercept, coefficients on (W1, W2, V)) of x_a."""
    return -0.4 + DELTA * s + GAMMA * a * s, np.array([t * a + 0.5, 0.3, 0.5])


def term(a, rule, t, c, m, s, latent=True):
    """E[h_a(x_a) 1{z > 0}] for one size score s."""
    mu, beta = lin(a, t, s)
    b0, b = rule[0], np.asarray(rule[1:], dtype=float)
    var_x = beta @ beta
    cov = beta @ b
    var_z = b @ b
    k = c + m * a
    sd_x = np.sqrt(var_x)
    if var_z == 0:  # a constant rule
        if b0 <= 0:
            return 0.0
        return integrate.quad(lambda x: h(x, k, latent) * norm.pdf(x, mu, sd_x), -np.inf, np.inf, epsabs=1e-13, epsrel=1e-12)[0]
    cond_var = var_z - cov * cov / var_x
    if cond_var <= 1e-14 * var_z:
        # z = b0 + (cov / var_x) (x - mu): a half-line in x
        slope = cov / var_x
        x0 = mu - b0 / slope
        lo, hi = (x0, np.inf) if slope > 0 else (-np.inf, x0)
        return integrate.quad(lambda x: h(x, k, latent) * norm.pdf(x, mu, sd_x), lo, hi, epsabs=1e-13, epsrel=1e-12)[0]
    sd_c = np.sqrt(cond_var)

    def f(x):
        return h(x, k, latent) * norm.cdf((b0 + cov / var_x * (x - mu)) / sd_c) * norm.pdf(x, mu, sd_x)

    return integrate.quad(f, mu - 12 * sd_x, mu + 12 * sd_x, epsabs=1e-13, epsrel=1e-12, limit=400)[0]


def value_at(rule, t, c, m, s, latent=True):
    mu0, beta0 = lin(0, t, s)
    e0 = integrate.quad(lambda x: h(x, c, latent) * norm.pdf(x, mu0, np.sqrt(beta0 @ beta0)), -np.inf, np.inf, epsabs=1e-13, epsrel=1e-12)[0]
    return e0 + term(1, rule, t, c, m, s, latent) - term(0, rule, t, c, m, s, latent)


def rule_law_value(rule, t, c, m, equal=True, latent=True):
    if equal:
        return value_at(rule, t, c, m, 0.0, latent)
    w = SIZES / SIZES.sum()  # row weights: P(N) uniform times N / E[N]
    return float(sum(wi * value_at(rule, t, c, m, float(size_score(n)), latent) for wi, n in zip(w, SIZES)))


def monte_carlo(rule, t, c, m, equal=True, n=10_000_000, chunk=1_000_000, seed=1):
    rng = np.random.default_rng(seed)
    tot = sq = 0.0
    for _ in range(n // chunk):
        w1, w2, v = rng.normal(size=(3, chunk))
        if equal:
            s = np.zeros(chunk)
        else:
            s = size_score(rng.choice(SIZES, size=chunk, p=SIZES / SIZES.sum()))
        d = rule[0] + rule[1] * w1 + rule[2] * w2 + rule[3] * v > 0
        x1 = -0.4 + (t + 0.5) * w1 + 0.3 * w2 + 0.5 * v + DELTA * s + GAMMA * s
        x0 = -0.4 + 0.5 * w1 + 0.3 * w2 + 0.5 * v + DELTA * s
        q = np.where(d, h(x1, c + m), h(x0, c))
        tot += q.sum()
        sq += (q * q).sum()
    mean = tot / n
    return mean, float(np.sqrt((sq / n - mean * mean) / n))


REVIEW_F7 = {"1(W1>0)": (0.57761, 0.00004, (+72.6, +36.2, +24.3)),
             "1(W1+0.5V>0)": (0.56268, 0.00004, (+14.6, +7.5, +5.3)),
             "1(W2>1)": (0.46386, 0.00003, (+9.5, +0.1, +5.9)),
             "1(0.3+W1-0.4W2+0.6V>0)": (0.54975, 0.00005, (-19.5, -21.9, +7.5))}
CASES = [
    ("1(W1>0)", (0, 1, 0, 0), 4.0, True),
    ("1(W1+0.5V>0)", (0, 1, 0, 0.5), 4.0, True),
    ("1(W2>1)", (-1, 0, 1, 0), 4.0, True),
    ("1(0.3+W1-0.4W2+0.6V>0)", (0.3, 1, -0.4, 0.6), 4.0, True),
    ("1(-0.5+0.6W1+0.8V>0)", (-0.5, 0.6, 0, 0.8), 4.0, True),
    ("anti 1(W1<0)", (0, -1, 0, 0), -4.0, True),
    ("unequal 1(W1>0)", (0, 1, 0, 0), 4.0, False),
    ("unequal 1(0.3+W1-0.4W2+0.6V>0)", (0.3, 1, -0.4, 0.6), 4.0, False),
]
print("1. exact half-space value against Monte Carlo (1e7 rows), strong latent c = -4, m = 8")
for name, rule, t, equal in CASES:
    tq = time.process_time()
    exact = rule_law_value(rule, t, -4.0, 8.0, equal)
    cost = time.process_time() - tq
    mc, se = monte_carlo(rule, t, -4.0, 8.0, equal)
    line = f"  {name:32s} exact {exact:.6f}  MC {mc:.6f} (se {se:.6f})  {(exact - mc) / se:+.2f} se  [{cost:.2f} CPU s]"
    if name in REVIEW_F7:
        rm, rse, gh = REVIEW_F7[name]
        line += f"  review MC {rm:.5f}: {(exact - rm) / rse:+.1f} se; tensor GH20/40/60 {gh[0]:+.1f}/{gh[1]:+.1f}/{gh[2]:+.1f} se"
    print(line, flush=True)
v_lat = rule_law_value((0, 1, 0, 0), 4.0, -4.0, 8.0, True)
v_nolat = rule_law_value((0, 1, 0, 0), 4.0, -4.0, 8.0, True, latent=False)
print(f"  witness: u = 0 in place of the latent integral moves the value of 1(W1>0) from {v_lat:.5f} to {v_nolat:.5f}, "
      f"{(v_nolat - v_lat) / 0.00025:+.0f} MC SEs at 4e6 rows (SE 0.00025)")

print("\n2. SD over clusters of each estimand's value given u (equal sizes; 400,000 rows, 40 latent nodes)")
rng = np.random.default_rng(3)
n = 400_000
w1, w2, v = rng.normal(size=(3, n))
g = expit(0.3 * w1 + 0.6 * w2 + 0.8 * v)
xu, wu = np.polynomial.hermite_e.hermegauss(40)
wu = wu / wu.sum()
for tag, t, c, m in (("strong rule law (t=4, c=-4, m=8)", 4.0, -4.0, 8.0), ("weak rule law (t=4, c=3, m=0)", 4.0, 3.0, 0.0),
                     ("anti-aligned strong law (t=-4, c=-4, m=8)", -4.0, -4.0, 8.0)):
    d = (w1 > 0).astype(float) if t > 0 else (w1 < 0).astype(float)
    out = {k: [] for k in ("Static(1) mean", "learned-rule mean", "natural course E[Y]",
                           "learned rule vs Static(1)", "learned rule vs natural course")}
    for u in xu:
        q1 = expit(-0.4 + t * w1 + 0.5 * w1 + 0.3 * w2 + 0.5 * v + (c + m) * u)
        q0 = expit(-0.4 + 0.5 * w1 + 0.3 * w2 + 0.5 * v + c * u)
        qd = d * q1 + (1 - d) * q0
        qn = g * q1 + (1 - g) * q0
        out["Static(1) mean"].append(q1.mean()); out["learned-rule mean"].append(qd.mean())
        out["natural course E[Y]"].append(qn.mean()); out["learned rule vs Static(1)"].append((qd - q1).mean())
        out["learned rule vs natural course"].append((qd - qn).mean())
    print(f"  {tag}; limit rule {'1{W1>0}' if t > 0 else '1{W1<0}'}, follow share {np.mean(d * g + (1 - d) * (1 - g)):.3f}")
    for k, vals in out.items():
        vals = np.array(vals); mu = (wu * vals).sum(); sd = np.sqrt((wu * (vals - mu) ** 2).sum())
        print(f"    {k:32s} mean {mu:.3f}  sd over clusters {sd:.3f}")

from scipy.interpolate import CubicSpline

GRID = np.linspace(-40.0, 40.0, 6001)
TABLE = {}


def h_table(k):
    if k not in TABLE:
        TABLE[k] = CubicSpline(GRID, h(GRID, k))
    return TABLE[k]


ZL, WL = np.polynomial.legendre.leggauss(64)
XH, WH = np.polynomial.hermite_e.hermegauss(40)
WH = WH / WH.sum()


def fast_term(a, rule, t, c, m, s):
    mu, beta = lin(a, t, s)
    b0, b = rule[0], np.asarray(rule[1:], dtype=float)
    var_x, cov, var_z = beta @ beta, beta @ b, b @ b
    hk = h_table(c + m * a)
    if var_z == 0:
        return float(b0 > 0) * float(np.sum(WH * hk(mu + np.sqrt(var_x) * XH)))
    sd_z = np.sqrt(var_z)
    cond_sd = np.sqrt(max(var_x - cov * cov / var_z, 0.0))
    # z in (0, b0 + 12 sd_z): Gauss-Legendre on the half-line, truncated at 12 SD
    lo, hi = 0.0, max(b0 + 12 * sd_z, 0.0)
    if hi <= lo:
        return 0.0
    z = lo + (hi - lo) * (ZL + 1) / 2
    wz = (hi - lo) / 2 * WL * norm.pdf(z, b0, sd_z)
    xm = mu + cov / var_z * (z - b0)
    inner = (WH[None, :] * hk(xm[:, None] + cond_sd * XH[None, :])).sum(axis=1)
    return float(np.sum(wz * inner))


def fast_value(rule, t, c, m, equal=True):
    def at(s):
        mu0, beta0 = lin(0, t, s)
        e0 = float(np.sum(WH * h_table(c)(mu0 + np.sqrt(beta0 @ beta0) * XH)))
        return e0 + fast_term(1, rule, t, c, m, s) - fast_term(0, rule, t, c, m, s)
    if equal:
        return at(0.0)
    w = SIZES / SIZES.sum()
    return float(sum(wi * at(float(size_score(n))) for wi, n in zip(w, SIZES)))


print("\n3. declared implementation (tabulated h_a, Gauss-Legendre in z, Gauss-Hermite in x given z)")
worst = 0.0
for name, rule, t, equal in CASES:
    d = abs(fast_value(rule, t, -4.0, 8.0, equal) - rule_law_value(rule, t, -4.0, 8.0, equal))
    worst = max(worst, d)
    print(f"  {name:32s} |fast - adaptive| {d:.2e}")
fold_rules = [(0.3, 1, -0.4, 0.6), (0.1, 0.9, -0.2, 0.5), (-0.2, 1.1, 0.1, 0.7), (0.0, 0.8, -0.3, 0.4), (0.2, 1.2, 0.0, 0.6)]
fast_value(fold_rules[0], 4.0, -4.0, 8.0, False)  # tables built once per law
tq = time.process_time()
for _ in range(20):
    sum(fast_value(r, 4.0, -4.0, 8.0, False) for r in fold_rules) / 5
per_draw = (time.process_time() - tq) / 20
print(f"  largest difference {worst:.2e}; CPU per stacked draw on the unequal law (five fold rules, 17 sizes) {per_draw * 1000:.1f} ms")
print(f"cpu {time.process_time() - t0:.0f} s")
