# Natural-course contrast benchmark: lambda* = max_d (E r_d - 1)/(E 1/g_s(d) - 1) over deterministic d.
# Plan 2.9 bracket: lambda_hi = max_{i,a} r_a g_s(a); claims F(lambda_hi) <= 0.
import itertools, numpy as np
rng = np.random.default_rng(1)
bad = 0; worst = 0
for trial in range(2000):
    m = rng.integers(1, 4); K = 2
    p = rng.dirichlet(np.ones(m))
    gs = rng.uniform(0.1, 0.9, m); gs = np.c_[gs, 1 - gs]
    r = (1 / gs) * rng.uniform(1.0, 1.6, (m, K))        # r_a >= 1/g_s(a) (Jensen)
    lam_hi = (r * gs).max()
    best = max((p @ r[np.arange(m), d] - 1) / (p @ (1 / gs[np.arange(m), d]) - 1)
               for d in itertools.product(range(K), repeat=m))
    F = p @ (r - lam_hi / gs).max(axis=1) + lam_hi - 1
    if F > 1e-12:
        bad += 1; worst = max(worst, best / lam_hi)
print("laws", 2000, "F(lambda_hi) > 0 in", bad, "| worst lambda*/lambda_hi", round(worst, 3))
# one-cell example
gs, r = np.array([.5, .5]), np.array([2.2, 2.2])
lh = (r * gs).max(); print("example lambda_hi", lh, "lambda*", (2.2 - 1) / (2 - 1), "F(lambda_hi)", (r - lh / gs).max() + lh - 1)
# Proposed bracket: (lambda_hi * m - 1)/(m - 1), m = E[1/max_a g_s] = min_d E[1/g_s(d)] > 1.
rng = np.random.default_rng(2); viol = 0
for trial in range(2000):
    m_ = rng.integers(1, 4); p = rng.dirichlet(np.ones(m_))
    gs = rng.uniform(0.1, 0.9, m_); gs = np.c_[gs, 1 - gs]
    r = (1 / gs) * rng.uniform(1.0, 1.6, (m_, 2))
    lam_hi = (r * gs).max(); mm = p @ (1 / gs.max(axis=1))
    hi = (lam_hi * mm - 1) / (mm - 1)
    F = p @ (r - hi / gs).max(axis=1) + hi - 1
    viol += F > 1e-12
print("proposed bracket: F(hi) > 0 in", viol, "of 2000")
