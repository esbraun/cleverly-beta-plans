"""Size of the (e2) derivative term on X40 plan law P, tau = 2.

Policy at each node: Scale(1.05, cap=theta_t), theta_t = 90th percentile of the observed A_t.
d(a) = 1.05 a if 1.05 a <= theta else a.  dPhi/dtheta_t by the plan's formula
E_{intervened H_t}[ g_t(theta/c | H_t) (1/c) (m_t(theta, H_t) - m_t(theta/c, H_t)) ],
cross-checked by a common-random-number finite difference of Phi.
"""

import numpy as np
from scipy.stats import norm

rng = np.random.default_rng(20261014)
C = 1.05
Q = 0.9


def expit(x):
    return 1.0 / (1.0 + np.exp(-x))


def lmean(w1, a_prev, l_prev):
    return expit(0.3 + 0.6 * w1 - 0.35 * (a_prev - 6.0) + 0.8 * l_prev)


def amean(a_prev, l, w1):
    return 4.0 + 0.3 * a_prev + 0.8 * l + 0.4 * w1


def upper(l):
    return 8.0 + 2.0 * l


def tn_pdf(x, mu, hi):
    lo_c, hi_c = norm.cdf(2.0 - mu), norm.cdf(hi - mu)
    inside = (x >= 2.0) & (x <= hi)
    return np.where(inside, norm.pdf(x - mu) / (hi_c - lo_c), 0.0)


def tn_draw(u, mu, hi):
    lo_c, hi_c = norm.cdf(2.0 - mu), norm.cdf(hi - mu)
    return mu + norm.ppf(lo_c + u * (hi_c - lo_c))


def ymean(a1, a2, l2, w1):
    return expit(1.5 - 0.35 * a2 + 0.9 * l2 + 0.3 * w1 - 0.1 * (a1 - 6.0))


def policy(a, theta):
    return np.where(C * a <= theta, C * a, a)


# Observed law: quantiles of A_1 and A_2, and their marginal densities at the quantile.
N = 2_000_000
w1 = rng.standard_normal(N)
l1 = (rng.random(N) < lmean(w1, 6.0, 0.0)).astype(float)
a1 = tn_draw(rng.random(N), amean(6.0, l1, w1), upper(l1))
l2 = (rng.random(N) < lmean(w1, a1, l1)).astype(float)
a2 = tn_draw(rng.random(N), amean(a1, l2, w1), upper(l2))
y = (rng.random(N) < ymean(a1, a2, l2, w1)).astype(float)
th1, th2 = np.quantile(a1, Q), np.quantile(a2, Q)
bw = 0.05
f1 = np.mean(np.abs(a1 - th1) < bw) / (2 * bw)
f2 = np.mean(np.abs(a2 - th2) < bw) / (2 * bw)
sd_if1 = np.sqrt(Q * (1 - Q)) / f1
sd_if2 = np.sqrt(Q * (1 - Q)) / f2
print(f"theta = ({th1:.3f}, {th2:.3f}); f(theta) = ({f1:.4f}, {f2:.4f}); SD(IF_theta) = ({sd_if1:.3f}, {sd_if2:.3f})")
print(f"E[Y] natural = {y.mean():.4f}, sqrt(E[m(1-m)]) = {np.sqrt(np.mean(ymean(a1,a2,l2,w1)*(1-ymean(a1,a2,l2,w1)))):.3f}")


def phi(theta1, theta2, n, seed):
    r = np.random.default_rng(seed)
    w = r.standard_normal(n)
    u = r.random((n, 5))
    l1_ = (u[:, 0] < lmean(w, 6.0, 0.0)).astype(float)
    a1n = tn_draw(u[:, 1], amean(6.0, l1_, w), upper(l1_))
    a1d = policy(a1n, theta1)
    l2_ = (u[:, 2] < lmean(w, a1d, l1_)).astype(float)
    a2n = tn_draw(u[:, 3], amean(a1d, l2_, w), upper(l2_))
    a2d = policy(a2n, theta2)
    return np.mean(ymean(a1d, a2d, l2_, w))


# Analytic dPhi/dtheta_2: intervened history up to node 2, last-node regression closed form.
n = 2_000_000
r = np.random.default_rng(7)
w = r.standard_normal(n)
u = r.random((n, 3))
l1_ = (u[:, 0] < lmean(w, 6.0, 0.0)).astype(float)
a1n = tn_draw(u[:, 1], amean(6.0, l1_, w), upper(l1_))
a1d = policy(a1n, th1)
l2_ = (u[:, 2] < lmean(w, a1d, l1_)).astype(float)
mu2 = amean(a1d, l2_, w)
g = tn_pdf(th2 / C, mu2, upper(l2_))
d2 = np.mean(g / C * (ymean(a1d, th2, l2_, w) - ymean(a1d, th2 / C, l2_, w)))
print(f"dPhi/dtheta_2 analytic = {d2:.5f}")

# Finite differences (common random numbers) for both nodes.
h = 0.1
for name, (p, m) in {
    "theta_1": ((th1 + h, th2), (th1 - h, th2)),
    "theta_2": ((th1, th2 + h), (th1, th2 - h)),
}.items():
    vals = [(phi(*p, 4_000_000, s) - phi(*m, 4_000_000, s)) / (2 * h) for s in (11, 12, 13)]
    print(f"dPhi/d{name} finite difference = {np.mean(vals):.5f} (seeds spread {np.std(vals):.5f})")
    if name == "theta_1":
        d1 = np.mean(vals)

sd_term = np.sqrt((d1 * sd_if1) ** 2 + (d2 * sd_if2) ** 2)
print(f"SD of sum_t dPhi_t IF_t (independence bound, ignores cross-covariance) = {sd_term:.4f}")
print(f"upper bound with perfect positive correlation = {abs(d1) * sd_if1 + abs(d2) * sd_if2:.4f}")
print(f"Phi(theta_0) = {phi(th1, th2, 4_000_000, 11):.4f}")
