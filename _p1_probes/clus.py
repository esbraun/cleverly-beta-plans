"""Rev 2.1 probe (review 2, m5): iid-SE control for clustered_4k. W1 and the treatment are cluster level (logit pi = 0.6 W1), u ~ N(0, s^2)
on the outcome logit, clusters of size m. Ratio = iid SD / cluster-robust SD of the projection IC.
Run: python -I clus.py"""
import numpy as np
from scipy import stats
from scipy.special import expit
r = np.random.default_rng(11)
G = 200_000
for m, s in ((5, 0.5), (5, 1.0), (10, 0.5)):
    n = G * m
    W1 = np.repeat(r.uniform(-1, 1, G), m); W2 = r.uniform(-1, 1, n); W3 = r.uniform(-1, 1, n)
    u = np.repeat(r.normal(0, s, G), m)
    pi = expit(0.6 * W1); A = np.repeat(r.binomial(1, pi[::m]), m)
    lmf = lambda a: -0.3 + 0.6 * W1 - 0.4 * W2 + a * (0.3 + 0.5 * W1 + 0.4 * np.sin(np.pi * W3))
    Y = r.binomial(1, expit(lmf(A) + u))
    gh = np.polynomial.hermite_e.hermegauss(40); x, wq = gh[0], gh[1] / gh[1].sum()
    mum = lambda a: sum(wq_ * expit(lmf(a) + s * x_) for x_, wq_ in zip(x, wq))
    tau = mum(1) - mum(0); F = np.column_stack([np.ones(n), W1, W3])
    Mx = F.T @ F / n; beta = np.linalg.solve(Mx, F.T @ tau / n)
    pa = np.where(A == 1, pi, 1 - pi)
    IC = np.linalg.solve(Mx, (F * (tau - F @ beta)[:, None] + F * ((2 * A - 1) / pa * (Y - np.where(A == 1, mum(1), mum(0))))[:, None]).T).T
    v_iid = IC.var(0); Sg = IC.reshape(G, m, 3).sum(1); v_cl = (Sg ** 2).mean(0) / m
    ratio = np.sqrt(v_iid / v_cl)
    R = 2400; se_r = ratio / np.sqrt(2 * R); hi99 = ratio + stats.norm.ppf(0.995) * se_r
    pfail = stats.norm.cdf((0.93 - stats.norm.ppf(0.995) * se_r - ratio) / se_r)
    print(f"m={m} s={s}: iid/cluster SE ratio per coefficient={np.round(ratio, 3)}; W1 slope: P(iid-SE control's 99% interval lies below 0.93, R={R})={pfail[1]:.3f}")
