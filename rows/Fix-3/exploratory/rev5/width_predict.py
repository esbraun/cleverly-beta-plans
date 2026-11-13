"""Rev 6 (review 5, B1): predicted mean width of the skew-widened interval over the capped t.

NO SAMPLING AND NO FIT ON ANY HELD-OUT LAW.  From the true curve's moments 1-6 over the carrying
rows (finite sums or quadrature, closed-form residual moments), the delta-method sampling SD of the
sample skewness g of m curve terms, a_hat = g / (6 sqrt(m)) ~ N(a_pop, sd^2), and

    mean width ratio  W = 1 + K E|a_hat| / (2 t),   t = t_{0.975, max(nu_pop, 5)},  K = 2 z^2 + 1,

since the hull adds |a_hat| K se to one side of a 2 t se interval.  [derivation; a normal
approximation to the law of a_hat, which understates heavy tails of g and overstates nothing else.]

The same predictor is evaluated on two diagnosis laws whose widths were read (shrink_grid.out:
lognormal 0.6 ey[1][V=2] 1.064; H2 ey[1][V=2] 1.071), as a check of the approximation, and on the
held-out C1, C2, C3 cells to set and size the width clause of plan 9.6.
Usage: python width_predict.py
"""
from math import comb

import numpy as np
from scipy import stats
from scipy.special import expit, gammaln

import rev5_design as D

Z = stats.norm.ppf(0.975); K = 2 * Z * Z + 1


def central_from_raw(raw):
    """Central moments 0..6 from raw moments 0..6 (raw[0] = 1)."""
    mu = raw[1]
    return [sum(comb(k, j) * raw[j] * (-mu) ** (k - j) for j in range(k + 1)) for k in range(7)]


def curve_moments(pw, g, q1, q0, cm1, cm0, estimand):
    """E[u^k], k = 0..6, over the carrying rows; cm1, cm0: residual central moments 0..6 per cell."""
    pw = np.asarray(pw, float); pw = pw / pw.sum()
    if estimand == "ey1":
        psi = np.sum(pw * q1); c = q1 - psi; terms = [(g, 1 / g, cm1), (1 - g, 0.0 * g, None)]
    elif estimand == "ey0":
        psi = np.sum(pw * q0); c = q0 - psi; terms = [(g, 0.0 * g, None), (1 - g, 1 / (1 - g), cm0)]
    else:
        psi = np.sum(pw * (q1 - q0)); c = q1 - q0 - psi
        terms = [(g, 1 / g, cm1), (1 - g, -1 / (1 - g), cm0)]
    out = np.zeros(7)
    for k in range(7):
        tot = 0.0
        for pa, b, cm in terms:
            if cm is None:
                tot = tot + pa * c**k
            else:
                tot = tot + pa * sum(comb(k, j) * c ** (k - j) * b**j * cm[j] for j in range(k + 1))
        out[k] = np.sum(pw * tot)
    return out


def predict(mom, m):
    """(a_pop, sd(a_hat), E|a_hat|, nu_pop, width ratio) from E[u^k] over m carrying rows."""
    mu2, mu3, mu4 = mom[2], mom[3], mom[4]
    # delta method for g = M3c / M2c^{3/2} on the raw sample moments (M1, M2, M3)
    S = np.array([[mom[i + j] - mom[i] * mom[j] for j in (1, 2, 3)] for i in (1, 2, 3)])
    grad = np.array([-3 * mu2 / mu2**1.5, -1.5 * mu3 / mu2**2.5, 1 / mu2**1.5])
    var_g = grad @ S @ grad / m
    a_pop = mu3 / mu2**1.5 / (6 * np.sqrt(m))
    sd = np.sqrt(var_g) / (6 * np.sqrt(m))
    e_abs = sd * np.sqrt(2 / np.pi) * np.exp(-a_pop**2 / (2 * sd**2)) + a_pop * (1 - 2 * stats.norm.cdf(-a_pop / sd))
    kappa = mu4 / mu2**2
    nu = 2 * m / (kappa - 1)
    t = stats.t.ppf(0.975, max(nu, 5))
    return a_pop, sd, e_abs, nu, 1 + K * e_abs / (2 * t)


def cm_const(cms, shape):
    return [np.full(shape, x) for x in cms]


def lognormal_cm(s):
    raw = [np.exp(j * j * s * s / 2) for j in range(7)]
    return central_from_raw(raw)


def gamma_cm(k, s):
    raw = [np.exp(gammaln(k + j) - gammaln(k)) * s**j for j in range(7)]
    return central_from_raw(raw)


def laplace_cm(b):
    return [1.0, 0.0, 2 * b**2, 0.0, 24 * b**4, 0.0, 720 * b**6]


def beta_cm(mu, phi):
    a, b = mu * phi, (1 - mu) * phi
    raw = [np.exp(gammaln(a + j) - gammaln(a) + gammaln(a + b) - gammaln(a + b + j)) for j in range(7)]
    return central_from_raw(raw)


def hurdle_cm(pi, theta, k=1.5):
    raw = [np.ones_like(pi)] + [pi * theta**j * np.exp(gammaln(k + j) - gammaln(k)) for j in range(1, 7)]
    return central_from_raw(raw)


def show(label, m, rows, read=None):
    for nm, mom in rows.items():
        a, sd, ea, nu, w = predict(mom, m)
        extra = f"   read {read[nm]:.3f}" if read and nm in read else ""
        print(f"  {label:22s} {nm:11s} m {m:6.0f}  a_pop {a:+.4f}  sd(a_hat) {sd:.4f}  E|a_hat| {ea:.4f}  "
              f"nu_pop {nu:6.1f}  predicted width ratio {w:.3f}{extra}")


if __name__ == "__main__":
    print("check on diagnosis laws (widths read in shrink_grid.out):")
    w, pw, v = D.GH_X, D.GH_W, 2
    g = expit(-0.2 + 0.6 * w - 0.3 * v)
    cm = cm_const(lognormal_cm(0.6), w.shape)
    q0 = 1.0 + 0.5 * w + 0.3 * v + np.exp(0.18); q1 = q0 + 1.0
    show("lognormal 0.6", 200, {"ey[1][V=2]": curve_moments(pw, g, q1, q0, cm, cm, "ey1"),
                                "ate[V=2]": curve_moments(pw, g, q1, q0, cm, cm, "ate")},
         {"ey[1][V=2]": 1.064, "ate[V=2]": 1.042})
    wv = np.arange(3.0); pwv = np.array([0.2, 0.3, 0.5])        # stratified_law P(W | V = 2)
    g = expit(-0.2 + 0.5 * wv - 0.4 * 2)
    pi1, pi0 = expit(0.4 + 0.5 - 0.3 * wv + 0.4), expit(0.4 - 0.3 * wv + 0.4)
    th1, th0 = np.exp(0.3 + 0.4 + 0.25 * wv + 0.2), np.exp(0.3 + 0.25 * wv + 0.2)
    q1, q0 = 1.5 * pi1 * th1, 1.5 * pi0 * th0
    show("H2 (hurdle)", 120, {"ey[1][V=2]": curve_moments(pwv, g, q1, q0, hurdle_cm(pi1, th1), hurdle_cm(pi0, th0), "ey1"),
                              "ate[V=2]": curve_moments(pwv, g, q1, q0, hurdle_cm(pi1, th1), hurdle_cm(pi0, th0), "ate")},
         {"ey[1][V=2]": 1.071, "ate[V=2]": 1.039})

    print("\nheld-out laws (quadrature only, no sampling):")
    w, pw, v = D.GL_X, D.GL_W, 2
    g = expit(-0.3 + 0.8 * w - 0.3 * v)
    q0 = 0.5 + 0.6 * w + 0.4 * v; q1 = q0 + 0.8
    c1m, c0m = cm_const(gamma_cm(2.0, 1.6), w.shape), cm_const(gamma_cm(2.0, 1.0), w.shape)
    show("C1", 300, {e: curve_moments(pw, g, q1, q0, c1m, c0m, s) for e, s in (("ey[1][V=2]", "ey1"), ("ate[V=2]", "ate"))})
    wd = np.arange(4.0); pwd = D.C2_PW[2]
    g = expit(-0.4 + 0.5 * wd - 0.6 * 2)
    q1, q0 = D.c2_mu(1, wd, 2), D.c2_mu(0, wd, 2)
    show("C2", 300, {e: curve_moments(pwd, g, q1, q0, beta_cm(q1, 5.0), beta_cm(q0, 5.0), s)
                     for e, s in (("ey[1][V=2]", "ey1"), ("ate[V=2]", "ate"))})
    g = expit(-0.3 + 0.8 * w - 0.3 * v)
    q0 = 1.0 + 0.5 * w + 0.3 * v; q1 = q0 + 0.7
    l1, l0 = cm_const(laplace_cm(1.2), w.shape), cm_const(laplace_cm(0.8), w.shape)
    show("C3 (symmetric control)", 300, {e: curve_moments(pw, g, q1, q0, l1, l0, s)
                                         for e, s in (("ey[1][V=2]", "ey1"), ("ate[V=2]", "ate"))})
