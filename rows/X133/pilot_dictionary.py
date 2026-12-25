"""X133 pilot 2: the default dictionary with its support check, level at the null boundary.

    python pilot_dictionary.py power         power of the shipped rule at delta = 0.75
    python pilot_dictionary.py L FROM TO     cells FROM to TO with leverage limit L (L = 0: no check)
Every cell sits at the boundary of the null: CS = 0.75 SE, errors proportional.
Set OMP_NUM_THREADS=1 and OPENBLAS_NUM_THREADS=1. Four worker processes.
"""

import sys
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pilot
from pilot import critical, third_order
from scipy.interpolate import BSpline

DELTA = 0.75


def block(x, tr, q):
    """One covariate's columns, built from training rows: q splines, or one linear column (q=1)."""
    if q == 1:
        s = x[tr].std()
        return ((x - x[tr].mean()) / s)[:, None] if s > 0 else np.empty((len(x), 0))
    lo, hi = x[tr].min(), x[tr].max()
    knots = np.r_[[lo] * 4, np.quantile(x[tr], np.arange(1, q - 2) / (q - 2)), [hi] * 4]
    D = BSpline.design_matrix(np.clip(x, lo, hi - 1e-12 * (hi - lo)), knots, 3).toarray()[:, 1:]
    D = D - D[tr].mean(0)
    return D / D[tr].std(0)


def leverage(Z, tr, arms, n_eval):
    """Largest z' Sigma_a^{-1} z / n_eval over training rows and arms."""
    worst, ratio = 0.0, tr.sum() / n_eval
    for A in arms:
        S = (Z[tr] * A[tr][:, None]).T @ Z[tr]
        if np.linalg.cond(S) > 1e10:
            return np.inf
        worst = max(worst, np.einsum("ij,ij->i", Z[tr] @ np.linalg.inv(S), Z[tr]).max())
    return ratio * worst


def rows_needed(n):
    """Effective rows of each arm per fold behind every column: 100 at n = 5,000, growing as n^(1/4)."""
    return 100 * max(1.0, (n / 5000) ** 0.25)


def support(F, tr, arms, n_eval):
    """Smallest effective arm-row count (sum f^2)^2 / sum f^4 over the functions in F, per fold."""
    out = np.inf
    for A in arms:
        G = F[tr & (A == 1)] ** 2
        top, bottom = G.sum(0) ** 2, (G**2).sum(0)
        out = min(out, np.min(np.where(bottom > 0, top / np.where(bottom > 0, bottom, 1), 0)))
    return out * n_eval / tr.sum()


def bumps(x, tr, q):
    """The functions whose support is counted: levels, the centred line, or the raw splines."""
    values = np.unique(x[tr])
    if len(values) <= 4:
        return (x[:, None] == values) * 1.0
    if q == 1:
        return (x - x[tr].mean())[:, None]
    lo, hi = values[0], values[-1]
    knots = np.r_[[lo] * 4, np.quantile(x[tr], np.arange(1, q - 2) / (q - 2)), [hi] * 4]
    return BSpline.design_matrix(np.clip(x, lo, hi - 1e-12 * (hi - lo)), knots, 3).toarray()


def dictionary(X, tr, arms, n_eval, limit):
    """The plan's default dictionary; limit = 0 switches every support check off."""
    n, d = len(X), X.shape[1]
    m = min(A[tr].mean() for A in arms) * n_eval
    budget = int(m / np.log(m) ** 2) if m > np.e else 0
    many = np.array([len(np.unique(X[tr, j])) > 4 for j in range(d)])
    order = np.r_[np.flatnonzero(many), np.flatnonzero(~many)]
    level = np.where(many, 10, 1)
    need = rows_needed(n)
    if limit > 0:
        level = np.array(
            [int(support(bumps(X[:, j], tr, 1), tr, arms, n_eval) >= need) for j in range(d)]
        )
    size = lambda q: 1 + sum(q if many[j] else 1 for j in range(d) if level[j])
    q = next((q for q in range(10, 3, -1) if size(q) <= budget), 1)
    for j in range(d):
        if level[j] and many[j]:
            fits = limit == 0 or support(bumps(X[:, j], tr, q), tr, arms, n_eval) >= need
            level[j] = q if fits else 1
    kept = [j for j in order if level[j]]
    kept = kept[: max(budget - 1, 0)] if 1 + level.sum() > budget else kept
    ones = np.ones((n, 1))

    def build(lv, kept):
        return np.hstack([ones] + [block(X[:, j], tr, lv[j]) for j in kept])

    chosen, Z = [], ones  # keep a covariate only if its columns are independent of earlier ones
    for j in kept:
        B = np.hstack([Z, block(X[:, j], tr, level[j])])
        if all(
            np.linalg.matrix_rank(B[tr & (A == 1)], tol=1e-6 * n**0.5) == B.shape[1] for A in arms
        ):
            chosen, Z = [*chosen, j], B
    while limit > 0 and chosen and leverage(Z, tr, arms, n_eval) > limit:
        trials = []
        for r, j in enumerate(chosen):
            lower, keep = level.copy(), chosen
            if level[j] > 1:
                lower[j] = 1
            else:
                keep = [i for i in chosen if i != j]
            trials.append((leverage(build(lower, keep), tr, arms, n_eval), -r, lower, keep))
        _, _, level, chosen = min(trials, key=lambda t: t[:2])
        Z = build(level, chosen)
    return Z


# law -> (X, g, b, error direction h, noise SD); the propensity error is tp * h on the 1/g scale
def rare_level(share, treated, noise):
    def law(n, rng):
        r = (rng.random(n) < share) * 1.0
        return r[:, None], np.where(r == 1, treated, 0.5), 0 * r, r, np.where(r == 1, noise, 1.0)

    return law, 20.0


def level_at_limit(n, K, treated, noise, tp, factor=1.12):
    """A level that holds just enough treated rows for the support check to keep it."""
    share = factor * rows_needed(n) * K / n / min(treated, 0.5)
    law, _ = rare_level(share, treated, noise)
    return law, tp


def spline_edge(width):
    """One continuous covariate, both errors confined to its lowest `width` share of rows."""

    def law(n, rng):
        X = rng.random((n, 1))
        h = np.clip(1 - X[:, 0] / width, 0, None) ** 3
        return X, np.full(n, 0.3), X[:, 0], h, np.where(X[:, 0] < width, 0.05, 1.0)

    return law, 10.0


def poor_overlap(c):
    def law(n, rng):
        X = rng.random((n, 1))
        return X, 1 / (1 + np.exp(c * X[:, 0])), X[:, 0], X[:, 0] - 0.5, np.ones(n)

    return law, 1.8


def ordinary(d, rare=False, shift=0.0):
    def law(n, rng):
        X = rng.random((n, d))
        if rare:
            X[:, -1] = X[:, -1] < 0.02
        C = X - 0.5
        g = 1 / (1 + np.exp(-(shift + 1.2 * C[:, 0] + 1.2 * C[:, 1] - C[:, 2])))
        h = np.sqrt(12) * (X[:, 0] - 0.5)
        return X, g, X[:, 0] + X[:, 1], h, np.ones(n)

    return law, 0.25 if shift == 0 else 4.0


CELLS = {
    "rare level 2%, 5000, 2": (rare_level(0.02, 0.2, 0.05), 5000, 2, 6000),
    "rare level 2%, 5000, 10": (rare_level(0.02, 0.2, 0.05), 5000, 10, 4000),
    "rare level 6%, 5000, 2": (rare_level(0.06, 0.2, 0.05), 5000, 2, 6000),
    "rare level 10%, 5000, 2": (rare_level(0.10, 0.2, 0.05), 5000, 2, 6000),
    "rare level 25%, 5000, 2": (rare_level(0.25, 0.2, 0.05), 5000, 2, 6000),
    "poor overlap, 5000, 2": (poor_overlap(5.0), 5000, 2, 1200),
    "moderate overlap, 5000, 2": (poor_overlap(3.0), 5000, 2, 1200),
    "ordinary d5, 5000, 2": (ordinary(5), 5000, 2, 1200),
    "ordinary d5, 5000, 10": (ordinary(5), 5000, 10, 400),
    "ordinary d5 + 2% dummy, 5000, 2": (ordinary(5, rare=True), 5000, 2, 1200),
    "ordinary d5, 20000, 2": (ordinary(5), 20000, 2, 400),
    "6% treated d5, 5000, 2": (ordinary(5, shift=-2.9), 5000, 2, 6000),
    "6% treated d3, 5000, 2": (ordinary(3, shift=-2.9), 5000, 2, 6000),
    "at the limit: 0.5 treated, error 1, 5000, 2": (
        level_at_limit(5000, 2, 0.5, 0.05, 1.0),
        5000,
        2,
        8000,
    ),
    "at the limit: 0.5 treated, error 2, 5000, 2": (
        level_at_limit(5000, 2, 0.5, 0.05, 2.0),
        5000,
        2,
        8000,
    ),
    "at the limit: 0.5 treated, error 8, 5000, 2": (
        level_at_limit(5000, 2, 0.5, 0.05, 8.0),
        5000,
        2,
        8000,
    ),
    "at the limit: 0.2 treated, error 5, 5000, 2": (
        level_at_limit(5000, 2, 0.2, 0.05, 5.0),
        5000,
        2,
        8000,
    ),
    "at the limit: 0.5 treated, error 1, 50000, 2": (
        level_at_limit(50000, 2, 0.5, 0.05, 1.0),
        50000,
        2,
        3200,
    ),
    "at the limit: 0.5 treated, error 2, 50000, 2": (
        level_at_limit(50000, 2, 0.5, 0.05, 2.0),
        50000,
        2,
        3200,
    ),
    "at the limit: 0.5 treated, error 8, 50000, 2": (
        level_at_limit(50000, 2, 0.5, 0.05, 8.0),
        50000,
        2,
        3200,
    ),
    "at the limit: 0.2 treated, error 5, 50000, 2": (
        level_at_limit(50000, 2, 0.2, 0.05, 5.0),
        50000,
        2,
        3200,
    ),
    "at the limit: 0.5 treated, error 2, 50000, 10": (
        level_at_limit(50000, 10, 0.5, 0.05, 2.0),
        50000,
        10,
        800,
    ),
    "at the limit: 0.2 treated, error 5, 50000, 10": (
        level_at_limit(50000, 10, 0.2, 0.05, 5.0),
        50000,
        10,
        800,
    ),
    "spline edge 1/2, 5000, 2": (spline_edge(0.5), 5000, 2, 4000),
    "spline edge 1/8, 50000, 2": (spline_edge(0.125), 50000, 2, 800),
}


def run(a):
    name, limit, R, seed = a
    (law, tp), n, K, _ = CELLS[name]
    X, g, b, h, sd = law(400000, np.random.default_rng(7))
    p = 1 / g + tp * h
    tb = 0.1
    for _ in range(80):
        a1 = g * p * (-tb * h)
        mean = np.mean(a1 + b + tb * h)
        second = np.mean(
            g * p**2 * (sd**2 + (tb * h) ** 2) + 2 * a1 * (b + tb * h) + (b + tb * h) ** 2
        )
        se = np.sqrt((second - mean**2) / n)
        tb = 0.5 * tb + 0.5 * DELTA * se / (tp * np.mean(g * h**2))
    rng = np.random.default_rng([seed, n, K, sum(map(ord, name))])
    z, out = critical(K), []
    for _ in range(R):
        X, g, b, h, sd = law(n, rng)
        A = (rng.random(n) < g) * 1.0
        Y = b + sd * rng.normal(size=n)
        bh, p = b + tb * h, 1 / g + tp * h
        fold = rng.permutation(np.arange(n) % K)
        ic = A * p * (Y - bh) + bh
        se_hat = ic.std(ddof=1) / n**0.5
        t, s, k, lev = np.empty(K), np.empty(K), 0, 0
        for v in range(K):
            te, tr = fold == v, fold != v
            Z = dictionary(X, tr, [A], te.sum(), limit)
            S = (Z[tr] * A[tr][:, None]).T @ Z[tr] / tr.sum()
            t[v], V = third_order(
                Z[te], [(1, A[te], A[te] * (bh[te] - Y[te]), A[te] * p[te] - 1, S)]
            )
            s[v], k, lev = V**0.5, Z.shape[1], leverage(Z, tr, [A], te.sum())
        t, s = t / se_hat, s / se_hat
        out.append(
            (
                (abs(t[0]) - DELTA) / s[0] > z,
                abs(t.mean()) - z * s.mean() > DELTA,
                t[0],
                s[0],
                k,
                lev,
            )
        )
    return out


def power_one(a):
    """pilot.py's power law and learners, read with the default dictionary (both arms checked)."""
    learner, n, K, limit, seed = a
    rng = np.random.default_rng([seed, n, K])
    X, A, Y, *_ = pilot.law(n, rng)
    fold = rng.permutation(np.arange(n) % K)
    out, gh, h1, h0 = [], np.empty(n), np.empty(n), np.empty(n)
    for v in range(K):
        te = fold == v
        ((gh[te], h1[te], h0[te]),) = pilot.nuisances(learner, X, A, Y, ~te, [X[te]])
    ic = A / gh * (Y - h1) - (1 - A) / (1 - gh) * (Y - h0) + h1 - h0
    se = ic.std(ddof=1) / n**0.5
    for v in range(K):
        te, tr = fold == v, fold != v
        Z = dictionary(X, tr, [A, 1 - A], te.sum(), limit)
        arms = [
            (g0, a, a[te] * (h[te] - Y[te]), a[te] / g[te] - 1)
            for g0, a, h, g in ((1, A, h1, gh), (-1, 1 - A, h0, 1 - gh))
        ]
        arms = [
            (g0, a[te], x, c, (Z[tr] * a[tr][:, None]).T @ Z[tr] / tr.sum()) for g0, a, x, c in arms
        ]
        t, V = third_order(Z[te], arms)
        out.append((te.mean() * t / se, te.mean() * V**0.5 / se, Z.shape[1]))
    t, s, k = np.array(out).T
    return abs(t.sum()), DELTA + critical(K) * s.sum(), k.mean()


POWER = [
    ("ridge0.02", 5000, 2, 80),
    ("ridge0.05", 5000, 2, 80),
    ("knn2", 5000, 2, 80),
    ("knn4", 5000, 2, 80),
    ("ridge0.011", 50000, 2, 40),
    ("correct", 5000, 2, 80),
    ("ridge0.1", 5000, 10, 80),
]


def main():
    if sys.argv[1] == "power":
        with ProcessPoolExecutor(4) as pool:
            for learner, n, K, R in POWER:
                jobs = [(learner, n, K, 0.07, s) for s in range(R)]
                t, threshold, k = np.array(list(pool.map(power_one, jobs))).T
                print(
                    f"{learner:10s} n {n} K {K} | statistic {t.mean():.2f} threshold "
                    f"{threshold.mean():.2f} | rejects {np.mean(t > threshold):.2f} | k {k.mean():.1f}",
                    flush=True,
                )
        return
    limit, names = float(sys.argv[1]), list(CELLS)[int(sys.argv[2]) : int(sys.argv[3])]
    with ProcessPoolExecutor(4) as pool:
        for name in names:
            start, R = time.time(), CELLS[name][3]
            o = np.array(sum(pool.map(run, [(name, limit, R // 4, s) for s in range(4)]), []))
            q = np.quantile(o[:, 2], [0.01, 0.5, 0.99])
            print(
                f"{name:44s} L {limit} | fold tail {o[:, 0].mean():.4f} (nominal "
                f"{0.025 / CELLS[name][2]:.4f}) combined {o[:, 1].mean():.4f} | T/SE 1,50,99% "
                f"{q[0]:.2f} {q[1]:.2f} {q[2]:.2f} s/SE {o[:, 3].mean():.2f} | k {o[:, 4].mean():.1f} "
                f"leverage {np.median(o[:, 5]):.3f} | {time.time() - start:.0f}s",
                flush=True,
            )


if __name__ == "__main__":
    main()
