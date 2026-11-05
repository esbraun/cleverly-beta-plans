"""Rev 2.1 probe (review 2, N1/N2): EP rescue of a declared misspecified outcome learner.
CATE: EPL d3_complex; log-CRR: EPL crr complex. Cross-fitted (5 folds) per-arm mu and logistic pi.
EP = Method 1 (offset logistic on the scaled outcome, weight 1/pi), cosine sieve k(n) = 3 (1k), 5 (4k).
Oracle = EPL's theta_{n,0} (P1-sources addendum A1): the ERM over F of the one-step risk with
the true nuisances (CATE: least squares of chi_0 on F; log-CRR: Newton on the one-step risk).
Run: python -I n1.py <cate|crr|d20> <reps> [R]
"""
import sys
import numpy as np
from scipy import stats
from scipy.special import expit, logit
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import SplineTransformer

rng = np.random.default_rng(20261105)
scale_kind, REPS = sys.argv[1], int(sys.argv[2])
K = {1000: 3, 4000: 5}

def cosb(W, k):
    cols = [np.ones(len(W))]
    for c in range(W.shape[1]):
        cols += [np.sqrt(2) * np.cos(j * np.pi * (W[:, c] + 1) / 2) for j in range(1, k + 1)]
    return np.column_stack(cols)

def newton(X, y, w, off, iters=50):
    b = np.zeros(X.shape[1])
    for _ in range(iters):
        p = expit(off + X @ b)
        g = X.T @ (w * (y - p)); H = (X * (w * p * (1 - p))[:, None]).T @ X + 1e-10 * np.eye(len(b))
        step = np.linalg.solve(H, g); b += step
        if np.abs(step).max() < 1e-10: break
    return b

def folds(n, r, k=5):
    return r.permutation(np.arange(n) % k)

if scale_kind == "cate":
    mu0f = lambda W: (W / 2 + np.sin(5 * W) + 1 / (W + 1.2)).sum(1)
    thf = lambda W: 1 + (W + np.sin(5 * W)).sum(1)
    G = rng.uniform(-1, 1, (1_000_000, 3)); lo = min(mu0f(G).min(), (mu0f(G) + thf(G)).min()) - 8.5
    hi = max(mu0f(G).max(), (mu0f(G) + thf(G)).max()) + 8.5
    def draw(n, overlap, r):
        W = r.uniform(-1, 1, (n, 3)); s = W.sum(1) / 3 if overlap == "moderate" else W.sum(1)
        pi = expit(s); A = r.binomial(1, pi)
        Y = mu0f(W) + A * thf(W) + np.clip(r.normal(0, 2, n), -8, 8)
        return W, A, (Y - lo) / (hi - lo), pi
    truth = lambda W: thf(W) / (hi - lo)
    learners = {"main_terms": lambda: LinearRegression(),
                "spline": lambda: make_pipeline(SplineTransformer(n_knots=5, degree=3), LinearRegression())}
    true_mu = lambda W, a: (mu0f(W) + a * thf(W) - lo) / (hi - lo)
elif scale_kind == "d20":
    C = np.full((20, 20), 0.4); np.fill_diagonal(C, 1.0); Lc = np.linalg.cholesky(C)
    def tmvn(n, r):
        out = np.empty((0, 20))
        while len(out) < n:
            Z = r.normal(size=(2 * n, 20)) @ Lc.T
            out = np.vstack([out, Z[(np.abs(Z) <= 2).all(1)]])
        return out[:n] / 2
    i = lambda k: k - 1
    mu0f = lambda W: (np.cos(4 * W[:, i(1)]) + np.cos(4 * W[:, i(5)]) + np.sin(4 * W[:, i(9)]) + 1 / (1.5 + W[:, i(15)]) + 1 / (1.5 + W[:, i(10)])) / 5 + (np.sin(5 * W[:, i(1)]) + np.sin(5 * W[:, i(5)]) + np.sin(5 * W[:, i(9)])) / 2
    thf = lambda W: 1 + (np.sin(4 * W[:, i(1)]) + np.sin(4 * W[:, i(5)]) + np.cos(4 * W[:, i(9)]) + 1.5 * (W[:, i(15)] ** 2 - W[:, i(10)] ** 2)) / 5
    lo, hi = -2.0 - 4.5, 2.0 + 1.5 + 4.5
    def draw(n, overlap, r):
        W = tmvn(n, r); pi = expit((W[:, i(1)] + W[:, i(5)] + W[:, i(9)] + W[:, i(11)] + W[:, i(19)]) / 1.3)
        A = r.binomial(1, pi); Y = mu0f(W) + A * thf(W) + np.clip(r.normal(0, 1, n), -4, 4)
        return W, A, (Y - lo) / (hi - lo), pi
    truth = lambda W: thf(W) / (hi - lo)
    learners = {"main_terms": lambda: LinearRegression(),
                "spline": lambda: make_pipeline(SplineTransformer(n_knots=5, degree=3), LinearRegression())}
    true_mu = lambda W, a: (mu0f(W) + a * thf(W) - lo) / (hi - lo)
else:
    lm0 = lambda W: -1 + 0.3 * W.sum(1) + np.sin(4 * W).sum(1) / 3
    thf = lambda W: -0.1 + 0.1 * (W + np.sin(4 * W)).sum(1)
    def draw(n, overlap, r):
        W = r.uniform(-1, 1, (n, 3)); s = W.sum(1) / 3 if overlap == "moderate" else W.sum(1)
        pi = expit(s); A = r.binomial(1, pi)
        m = expit(lm0(W)) * np.exp(A * thf(W)); Y = r.binomial(1, m).astype(float)
        return W, A, Y, pi
    truth = thf
    learners = {"main_terms": lambda: LogisticRegression(C=1e6, max_iter=2000),
                "arm_mean": lambda: __import__("sklearn.dummy", fromlist=["x"]).DummyClassifier(strategy="prior"),
                "w1_only": lambda: make_pipeline(__import__("sklearn.compose", fromlist=["x"]).ColumnTransformer([("k", "passthrough", [0])]), LogisticRegression(C=1e6, max_iter=2000)),
                "spline": lambda: make_pipeline(SplineTransformer(n_knots=5, degree=3), LogisticRegression(C=1e6, max_iter=2000))}
    true_mu = lambda W, a: expit(lm0(W)) * np.exp(a * thf(W))

def fit_mu(make, W, A, Y, a):
    m = make().fit(W[A == a], Y[A == a])
    return (lambda X: m.predict_proba(X)[:, 1]) if scale_kind == "crr" else (lambda X: m.predict(X))

def final_crr(F, m1, m0):
    s = m1 + m0
    return newton(F, m1 / s, s, np.zeros(len(s)))

def oracle_fit(F, A, Y, mu1, mu0, pa):
    if scale_kind != "crr":
        chi = mu1 - mu0 + (2 * A - 1) / pa * (Y - np.where(A == 1, mu1, mu0))
        return np.linalg.lstsq(F, chi, rcond=None)[0]
    r1 = A / pa * (Y - mu1); r0 = (1 - A) / pa * (Y - mu0)
    a = mu1 + mu0 + r1 + r0; bb = mu1 + r1
    beta = final_crr(F, mu1, mu0)
    for _ in range(100):
        p = expit(F @ beta); g = F.T @ (a * p - bb); H = (F * (a * p * (1 - p))[:, None]).T @ F
        step = np.linalg.solve(H, g); beta -= step
        if np.abs(step).max() < 1e-10: break
    assert np.linalg.eigvalsh(H).min() > 0, "one-step CRR risk not locally convex"
    return beta

def ep_fit(F, A, Y, mu1, mu0, pa):
    eps = 1e-4
    mu1 = np.clip(mu1, eps, 1 - eps); mu0 = np.clip(mu0, eps, 1 - eps)
    mA = np.where(A == 1, mu1, mu0)
    if scale_kind != "crr":
        X = F * (2 * A - 1)[:, None]
        g = newton(X, Y, 1 / pa, logit(mA))
        s1, s0 = expit(logit(mu1) + F @ g), expit(logit(mu0) - F @ g)
        return np.linalg.lstsq(F, s1 - s0, rcond=None)[0]
    X = np.column_stack([F, -A[:, None] * F])
    g = newton(X, Y, 1 / pa, logit(mA)); p = F.shape[1]
    s1 = expit(logit(mu1) + F @ g[:p] - F @ g[p:]); s0 = expit(logit(mu0) + F @ g[:p])
    return final_crr(F, s1, s0)

def t_fit(F, mu1, mu0):
    if scale_kind != "crr":
        return np.linalg.lstsq(F, mu1 - mu0, rcond=None)[0]
    return final_crr(F, np.clip(mu1, 1e-4, 1), np.clip(mu0, 1e-4, 1))

Wt = tmvn(20000, rng) if scale_kind == "d20" else rng.uniform(-1, 1, (20000, 3)); tht = truth(Wt)
z = stats.norm.ppf(0.99)
res = {}
OVERLAPS = ("limited",) if scale_kind == "d20" else ("moderate", "limited")
for overlap in OVERLAPS:
    for n in (1000, 4000):
        k = K[n]; Ft = cosb(Wt, k)
        out = {key: [] for name in learners for key in ("ep_" + name, "t_" + name)}
        for rep in range(REPS):
            W, A, Y, pi = draw(n, overlap, rng); F = cosb(W, k); fo = folds(n, rng)
            pa_true = np.where(A == 1, pi, 1 - pi)
            pi_n = np.empty(n); mus = {name: (np.empty(n), np.empty(n)) for name in learners}
            for j in range(5):
                tr, te = fo != j, fo == j
                lr = LogisticRegression(C=1e6, max_iter=2000).fit(W[tr], A[tr]); pi_n[te] = lr.predict_proba(W[te])[:, 1]
                for name, make in learners.items():
                    mus[name][0][te] = fit_mu(make, W[tr], A[tr], Y[tr], 1)(W[te])
                    mus[name][1][te] = fit_mu(make, W[tr], A[tr], Y[tr], 0)(W[te])
            pa_n = np.where(A == 1, pi_n, 1 - pi_n)
            ise = lambda b: np.mean((Ft @ b - tht) ** 2)
            # oracle-nuisance fit: the same EP procedure with the true mu and pi
            o = ise(oracle_fit(F, A, Y, true_mu(W, 1), true_mu(W, 0), pa_true))
            for name in learners:
                m1, m0 = mus[name]
                out["ep_" + name].append(np.log(ise(ep_fit(F, A, Y, m1, m0, pa_n)) / o))
                out["t_" + name].append(np.log(ise(t_fit(F, m1, m0)) / o))
        res[(overlap, n)] = {kk: (np.mean(v), np.std(v, ddof=1)) for kk, v in out.items()}
        print(f"{scale_kind} {overlap} n={n} k={k}: " + "  ".join(f"{kk} mean={m:.3f} sd={s:.3f}" for kk, (m, s) in res[(overlap, n)].items()), flush=True)

R = int(sys.argv[3]) if len(sys.argv) > 3 else 300
print(f"pass probabilities at R={R} per cell (normal approximation, one-sided 99%); oracle gate margin log 1.5, rescue gate margin log 3, growth margin log 1.25:")
for overlap in OVERLAPS:
    for name in learners:
        m4, s4 = res[(overlap, 4000)]["ep_" + name]; m1, s1 = res[(overlap, 1000)]["ep_" + name]
        se4 = s4 / np.sqrt(R)
        p15 = stats.norm.cdf((np.log(1.5) - z * se4 - m4) / se4)
        p3 = stats.norm.cdf((np.log(3) - z * se4 - m4) / se4)
        sed = np.sqrt(s4 ** 2 + s1 ** 2) / np.sqrt(R)
        p_growth = stats.norm.cdf((np.log(1.25) - z * sed - (m4 - m1)) / sed)
        mt, st = res[(overlap, 4000)]["t_" + name]; set_ = st / np.sqrt(R)
        c15 = 1 - stats.norm.cdf((np.log(1.5) - z * set_ - mt) / set_)
        c3 = 1 - stats.norm.cdf((np.log(3) - z * set_ - mt) / set_)
        print(f"  {overlap} learner={name}: EP P(upper < log 1.5)={p15:.3f} P(upper < log 3)={p3:.3f} P(growth gate)={p_growth:.3f} | T-learner P(fails log 1.5 gate)={c15:.3f} P(fails log 3 gate)={c3:.3f}")
