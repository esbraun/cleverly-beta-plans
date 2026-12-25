"""X133 pilot 2: the default dictionary with its support check, level at the null boundary.

    python pilot_dictionary.py dependent     learners that react to the other fold
    python pilot_dictionary.py designs       the same on ordinary designs: minority arm, skewed outcome
    python pilot_dictionary.py power         power of the shipped rule at delta = 0.75
    python pilot_dictionary.py L FROM TO     cells FROM to TO with leverage limit L (L = 0: no check;
                                              L < 0: limit -L without the outcome counts)
    python pilot_dictionary.py reviewed      45 events per fold, lognormal noise: arm mean and ATE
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


def support(F, tr, arms, n_eval, Y=None, Z=None):
    """Smallest effective count per fold over the arms and the functions in F.

    For f it is (sum f^2)^2 / sum f^4 over the arm's rows. With an outcome it is also
    3 (sum f^2 u^2)^2 / sum f^4 u^4, u the residual of Y on the columns Z in those rows, so
    normal noise counts in full and a rare outcome counts as three times its unexplained events.
    """
    out = np.inf
    for A in arms:
        rows = tr & (A == 1)
        G = F[rows] ** 2
        parts = [(1.0, G)]
        if Y is not None:
            y = Y[rows]
            u = residual(Z[rows], y)
            parts.append((3.0, G * u[:, None] ** 2))
        for scale, H in parts:
            top, bottom = H.sum(0) ** 2, (H**2).sum(0)
            safe = np.where(bottom > 0, bottom, 1)
            out = min(out, scale * np.min(np.where(bottom > 0, top / safe, 0)))
    return out * n_eval / tr.sum()


UNSEEN = 3  # none seen among many is compatible with three expected
VETO = 0.5  # share of rows_needed that both counts of the final check must reach


def residual(F, y):
    """Least-squares residual of y on F; rounding left by an exact fit is set to zero."""
    u = y - F @ np.linalg.lstsq(F, y, rcond=1e-10)[0]
    u[abs(u) <= 1e-9 * abs(y).max()] = 0.0
    return u


def direction_counts(Z, te, tr, reads, Y):
    """Effective counts behind the statistic's two linear parts, over all rows, per fold.

    The noise of the fold's statistic is close to the mean of u_i z_i'M E[z c] + c_i z_i'M E[z x]:
    only these two combinations f of the columns matter. Both are estimated on the fold itself.
    Each arm adds three unseen events of its largest squared residual at a typical value of f^2, so
    that a region without a single event does not pass as a region without noise. For a two-valued
    outcome they enter as one event of three times the size, which is stricter.
    reads holds (sign, arm, outcome fit, inverse probability) on all rows.
    """
    n, first, second = len(Z), [np.zeros(len(Z)), np.zeros(len(Z))], [[], []]
    for sign, A, bh, p in reads:
        rows = A == 1
        M = np.linalg.inv((Z[tr] * A[tr][:, None]).T @ Z[tr] / tr.sum())
        c, x, u = A * p - 1, A * (bh - Y), np.zeros(n)
        u[rows] = residual(np.c_[Z, bh][rows], Y[rows])
        for k, (e, other, use) in enumerate(((u, c, rows), (c, x, np.ones(n, bool)))):
            f = Z @ (M @ (Z[te].T @ other[te]))
            first[k] += sign * e * f
            g = f[use] ** 2
            size = np.max(e[use] ** 2) * (g**2).sum() / g.sum()
            lump = k == 0 and len(np.unique(Y[rows])) <= 2
            second[k] += [UNSEEN * size] if lump else [size] * UNSEEN
    out = []
    for v, unseen in zip(first, second, strict=True):
        w = np.r_[v**2, unseen]
        out.append(3 * w.sum() ** 2 / (w**2).sum() * te.mean() if w.any() else 0.0)
    return out


def readable(Z, te, tr, reads, Y):
    """The final check, asked only of a rejection. It reads evaluation rows, so it may only block."""
    return VETO == 0 or min(direction_counts(Z, te, tr, reads, Y)) >= VETO * rows_needed(len(Z))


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


def dictionary(X, tr, arms, n_eval, limit, Y=None):
    """The plan's default dictionary; limit = 0 switches every support check off.

    Returns None where the intercept alone lacks support: the call then refuses.
    """
    # training associations with the arms and the outcome rank the covariates
    targets = [v[tr] for v in [*arms, Y] if v is not None and np.ptp(v[tr]) > 0]
    varies = [j for j in range(X.shape[1]) if np.ptp(X[tr, j]) > 0]
    score = {j: sum(abs(np.corrcoef(X[tr, j], v)[0, 1]) for v in targets) for j in varies}
    top = sorted(varies, key=lambda j: -score[j])[: int(min(A[tr].sum() for A in arms) / 5)]
    linear = np.hstack([np.ones((len(X), 1))] + [block(X[:, j], tr, 1) for j in sorted(top)])
    if limit > 0 and support(linear[:, :1], tr, arms, n_eval, Y, linear) < rows_needed(len(X)):
        return None
    n, d = len(X), X.shape[1]
    m = min(A[tr].mean() for A in arms) * n_eval
    budget = int(m / np.log(m) ** 2) if m > np.e else 0
    many = np.array([len(np.unique(X[tr, j])) > 4 for j in range(d)])
    order = np.r_[np.flatnonzero(many), np.flatnonzero(~many)]
    level = np.where(many, 10, 1)
    need = rows_needed(n)
    if limit > 0:
        level = np.array(
            [
                int(support(bumps(X[:, j], tr, 1), tr, arms, n_eval, Y, linear) >= need)
                for j in range(d)
            ]
        )
    ones = np.ones((n, 1))

    def build(lv, kept):
        return np.hstack([ones] + [block(X[:, j], tr, lv[j]) for j in kept])

    full = lambda B: all(
        np.linalg.matrix_rank(B[tr & (A == 1)], tol=1e-6 * n**0.5) == B.shape[1] for A in arms
    )
    chosen, Z = [], ones  # linear columns: keep one only if independent of the earlier ones
    for j in order:
        B = np.hstack([Z, block(X[:, j], tr, 1)])
        if level[j] and B.shape[1] > Z.shape[1] and full(B):
            chosen, Z = [*chosen, j], B
    if limit > 0:  # a covariate too skewed to stay on its own
        alone = lambda j: leverage(np.hstack([ones, block(X[:, j], tr, 1)]), tr, arms, n_eval)
        chosen = [j for j in chosen if alone(j) <= limit]
    if 1 + len(chosen) > budget:
        top = sorted(chosen, key=lambda j: -score[j])[: max(budget - 1, 0)]
        chosen = [j for j in chosen if j in top]
    size = lambda q: 1 + sum(q if many[j] else 1 for j in chosen)
    q = next((q for q in range(10, 3, -1) if size(q) <= budget), 1)
    need_ok = lambda j: (
        limit == 0 or support(bumps(X[:, j], tr, q), tr, arms, n_eval, Y, linear) >= need
    )
    level = np.array([q if j in chosen and many[j] and need_ok(j) else 1 for j in range(d)])
    Z = build(level, chosen)
    if not full(Z):
        level[:] = 1
        Z = build(level, chosen)
    while limit > 0 and chosen and leverage(Z, tr, arms, n_eval) > limit:
        # least associated first (the later one on a tie); splines go to linear before any goes out
        least = min(reversed(chosen), key=lambda j: (level[j] == 1, score[j]))
        if level[least] > 1:
            level[least] = 1
        else:
            chosen = [j for j in chosen if j != least]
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


def few_events(rate, share=0.75, tp=8.0, treated=0.5):
    """A binary outcome with this rate in the level where the errors sit, 1/2 elsewhere."""

    def law(n, rng):
        r = (rng.random(n) < share) * 1.0
        b = np.where(r == 1, rate, 0.5)
        return r[:, None], np.full(n, treated), b, r, np.sqrt(b * (1 - b))

    law.outcome = lambda X, b, rng: (rng.random(len(b)) < b) * 1.0
    return law, tp


def explained(kind, q, size, g=0.5, tp=8.0, curved=False):
    """Covariates explain most of Y; the noise left is lognormal ("cost") or rare.

    curved: through an interaction with no linear part ("cost"), or a corner of two continuous
    covariates ("prevalent"), which no linear regression removes.
    """
    spread = np.sqrt((np.exp(q**2) - 1) * np.exp(q**2)) if kind == "cost" else 0

    def law(n, rng):
        X = rng.random((n, 3))
        if kind == "cost" and curved:
            b = np.sqrt(2) * np.cos(2 * np.pi * X[:, 0]) * np.sign(X[:, 1] - 0.5)
            return X, np.full(n, g), b, np.ones(n), np.full(n, size)
        if curved:
            s = (X[:, 0] < size**0.5) & (X[:, 1] < size**0.5)
            b = np.where(s, 1.0, q)
            return X, np.full(n, g), b, 1.0 - s, np.sqrt(b * (1 - b))
        if kind == "cost":
            X[:, 0] = rng.normal(size=n)
            return X, np.full(n, g), X[:, 0], np.ones(n), np.full(n, size)
        X[:, 0] = X[:, 0] < size
        b = np.where(X[:, 0] == 1, 1.0, q)
        return X, np.full(n, g), b, 1 - X[:, 0], np.sqrt(b * (1 - b))

    def outcome(X, b, rng):
        if kind == "cost":
            return b + size * (np.exp(q * rng.normal(size=len(b))) - np.exp(q**2 / 2)) / spread
        return (rng.random(len(b)) < b) * 1.0

    law.outcome = outcome
    return law, tp


SPIKE = 1 / 1250  # one treated row of the level in a sample of 5,000


def left_out(kind, share, q, tp, noise=1.0, d=0):
    """A three-level covariate coded without its first level, which holds all the error.

    There the outcome is rare (rate q), has lognormal noise (log SD q, SD noise), or has normal
    noise (SD noise) and, in one of 1,250 rows, a value q above the rest ("spike").
    """

    def law(n, rng):
        c = np.where(rng.random(n) < share, 0, 1 + (rng.random(n) < 0.5))
        h = (c == 0) * 1.0
        b = np.where(c == 0, q, 0.5) if kind == "rare" else 0 * h
        X = np.c_[c == 1, c == 2, rng.random((n, d))] * 1.0
        sd = np.sqrt(b * (1 - b)) if kind == "rare" else np.where(h == 1, noise, 1.0)
        if kind == "spike":
            sd = np.where(h == 1, np.sqrt(noise**2 + q**2 * SPIKE * (1 - SPIKE)), 1.0)
        return X, np.full(n, 0.5), b, h, sd

    def outcome(X, b, rng):
        if kind == "rare":
            return (rng.random(len(b)) < b) * 1.0
        if kind == "spike":
            e = noise * rng.normal(size=len(b)) + q * ((rng.random(len(b)) < SPIKE) - SPIKE)
        else:
            e = np.exp(q * rng.normal(size=len(b))) - np.exp(q**2 / 2)
            e = noise * e / np.sqrt((np.exp(q**2) - 1) * np.exp(q**2))
        return np.where(X[:, 0] + X[:, 1] == 0, e, rng.normal(size=len(b)))

    law.outcome = outcome
    return law, tp


def heavy_tail(log_sd, scale=0.1, tp=8.0):
    """Centred lognormal noise in the level where the errors sit, a coin flip elsewhere."""
    spread = np.sqrt((np.exp(log_sd**2) - 1) * np.exp(log_sd**2))

    def law(n, rng):
        r = (rng.random(n) < 0.75) * 1.0
        return r[:, None], np.full(n, 0.5), 0.5 * (1 - r), r, np.where(r == 1, scale, 0.5)

    def outcome(X, b, rng):
        e = np.exp(log_sd * rng.normal(size=len(b))) - np.exp(log_sd**2 / 2)
        return np.where(X[:, 0] == 1, scale * e / spread, rng.random(len(b)) < 0.5)

    law.outcome = outcome
    return law, tp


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
        level_at_limit(5000, 2, 0.5, 0.3, 1.0),
        5000,
        2,
        8000,
    ),
    "at the limit: 0.5 treated, error 2, 5000, 2": (
        level_at_limit(5000, 2, 0.5, 0.3, 2.0),
        5000,
        2,
        8000,
    ),
    "at the limit: 0.5 treated, error 8, 5000, 2": (
        level_at_limit(5000, 2, 0.5, 0.3, 8.0),
        5000,
        2,
        8000,
    ),
    "at the limit: 0.2 treated, error 5, 5000, 2": (
        level_at_limit(5000, 2, 0.2, 0.3, 5.0),
        5000,
        2,
        8000,
    ),
    "at the limit: 0.5 treated, error 1, 50000, 2": (
        level_at_limit(50000, 2, 0.5, 0.3, 1.0),
        50000,
        2,
        3200,
    ),
    "at the limit: 0.5 treated, error 2, 50000, 2": (
        level_at_limit(50000, 2, 0.5, 0.3, 2.0),
        50000,
        2,
        3200,
    ),
    "at the limit: 0.5 treated, error 8, 50000, 2": (
        level_at_limit(50000, 2, 0.5, 0.3, 8.0),
        50000,
        2,
        3200,
    ),
    "at the limit: 0.2 treated, error 5, 50000, 2": (
        level_at_limit(50000, 2, 0.2, 0.3, 5.0),
        50000,
        2,
        3200,
    ),
    "at the limit: 0.5 treated, error 2, 50000, 10": (
        level_at_limit(50000, 10, 0.5, 0.3, 2.0),
        50000,
        10,
        800,
    ),
    "at the limit: 0.2 treated, error 5, 50000, 10": (
        level_at_limit(50000, 10, 0.2, 0.3, 5.0),
        50000,
        10,
        800,
    ),
    "spline edge 1/2, 5000, 2": (spline_edge(0.5), 5000, 2, 4000),
    "spline edge 1/8, 50000, 2": (spline_edge(0.125), 50000, 2, 800),
    "events 5 per fold, error 8, 5000, 2": (few_events(0.00533333, tp=8.0), 5000, 2, 6000),
    "events 33 per fold, error 1, 5000, 2": (few_events(0.0355556, tp=1.0), 5000, 2, 6000),
    "events 33 per fold, error 2, 5000, 2": (few_events(0.0355556, tp=2.0), 5000, 2, 6000),
    "events 33 per fold, error 8, 5000, 2": (few_events(0.0355556, tp=8.0), 5000, 2, 6000),
    "events 43 per fold, error 1, 5000, 2": (few_events(0.0462222, tp=1.0), 5000, 2, 6000),
    "events 43 per fold, error 2, 5000, 2": (few_events(0.0462222, tp=2.0), 5000, 2, 6000),
    "events 43 per fold, error 8, 5000, 2": (few_events(0.0462222, tp=8.0), 5000, 2, 6000),
    "lognormal 0.5, 5000, 2": (heavy_tail(0.5), 5000, 2, 6000),
    "lognormal 1.0, 5000, 2": (heavy_tail(1.0), 5000, 2, 6000),
    "lognormal 2.5, 5000, 2": (heavy_tail(2.5), 5000, 2, 6000),
    "events 9 per fold, error 8, 50000, 2": (few_events(0.000948416, tp=8.0), 50000, 2, 2000),
    "events 59 per fold, error 1, 50000, 2": (few_events(0.00632277, tp=1.0), 50000, 2, 2000),
    "events 59 per fold, error 2, 50000, 2": (few_events(0.00632277, tp=2.0), 50000, 2, 2000),
    "events 59 per fold, error 8, 50000, 2": (few_events(0.00632277, tp=8.0), 50000, 2, 2000),
    "events 77 per fold, error 1, 50000, 2": (few_events(0.0082196, tp=1.0), 50000, 2, 2000),
    "events 77 per fold, error 2, 50000, 2": (few_events(0.0082196, tp=2.0), 50000, 2, 2000),
    "events 77 per fold, error 8, 50000, 2": (few_events(0.0082196, tp=8.0), 50000, 2, 2000),
    "lognormal 0.5, 50000, 2": (heavy_tail(0.5), 50000, 2, 2000),
    "lognormal 1.0, 50000, 2": (heavy_tail(1.0), 50000, 2, 2000),
    "lognormal 2.5, 50000, 2": (heavy_tail(2.5), 50000, 2, 2000),
    "cost 2.5, SD .5, error 2, 5000, 2": (explained("cost", 2.5, 0.5, tp=2.0), 5000, 2, 6000),
    "cost 2.5, SD .07, error 8, 5000, 2": (explained("cost", 2.5, 0.07), 5000, 2, 6000),
    "cost 2, SD .5, error 2, 5000, 2": (explained("cost", 2.0, 0.5, tp=2.0), 5000, 2, 4000),
    "cost 1, SD .5, error 2, 5000, 2": (explained("cost", 1.0, 0.5, tp=2.0), 5000, 2, 4000),
    "cost 0.7, SD .5, error 2, 5000, 2": (explained("cost", 0.7, 0.5, tp=2.0), 5000, 2, 4000),
    "cost 2.5, SD .3, error 2, 50000, 2": (explained("cost", 2.5, 0.3, tp=2.0), 50000, 2, 1200),
    "cost 1, SD .3, error 2, 50000, 2": (explained("cost", 1.0, 0.3, tp=2.0), 50000, 2, 1200),
    "prevalent, rate .0015, error 8, 5000, 2": (
        explained("prevalent", 0.0015, 0.05),
        5000,
        2,
        4000,
    ),
    "prevalent, rate .0015, error 2, 5000, 2": (
        explained("prevalent", 0.0015, 0.05, tp=2.0),
        5000,
        2,
        4000,
    ),
    "prevalent, rate .04, error 8, 5000, 2": (explained("prevalent", 0.04, 0.05), 5000, 2, 4000),
    "prevalent, rate .00015, error 8, 50000, 2": (
        explained("prevalent", 0.00015, 0.05),
        50000,
        2,
        1200,
    ),
    "prevalent, rate .006, error 8, 50000, 2": (
        explained("prevalent", 0.006, 0.05),
        50000,
        2,
        1200,
    ),
    "curved cost 2.5, SD .5, error 2, 5000, 2": (
        explained("cost", 2.5, 0.5, tp=2.0, curved=True),
        5000,
        2,
        6000,
    ),
    "curved cost 2.5, SD .07, error 8, 5000, 2": (
        explained("cost", 2.5, 0.07, curved=True),
        5000,
        2,
        6000,
    ),
    "curved cost 2, SD .5, error 2, 5000, 2": (
        explained("cost", 2.0, 0.5, tp=2.0, curved=True),
        5000,
        2,
        6000,
    ),
    "curved cost 1.5, SD .5, error 2, 5000, 2": (
        explained("cost", 1.5, 0.5, tp=2.0, curved=True),
        5000,
        2,
        6000,
    ),
    "curved cost 1, SD .5, error 2, 5000, 2": (
        explained("cost", 1.0, 0.5, tp=2.0, curved=True),
        5000,
        2,
        6000,
    ),
    "curved cost 2.5, SD .3, error 2, 50000, 2": (
        explained("cost", 2.5, 0.3, tp=2.0, curved=True),
        50000,
        2,
        1200,
    ),
    "curved prevalent, rate .0015, error 8, 5000, 2": (
        explained("prevalent", 0.0015, 0.05, curved=True),
        5000,
        2,
        6000,
    ),
    "curved prevalent, rate .006, error 8, 5000, 2": (
        explained("prevalent", 0.006, 0.05, curved=True),
        5000,
        2,
        6000,
    ),
    "curved prevalent, rate .012, error 8, 5000, 2": (
        explained("prevalent", 0.012, 0.05, curved=True),
        5000,
        2,
        6000,
    ),
    "curved prevalent, rate .02, error 8, 5000, 2": (
        explained("prevalent", 0.02, 0.05, curved=True),
        5000,
        2,
        6000,
    ),
    "curved prevalent, rate .00015, error 8, 50000, 2": (
        explained("prevalent", 0.00015, 0.05, curved=True),
        50000,
        2,
        1200,
    ),
    "events 2 per fold, error 8, 5000, 2": (few_events(0.0021333, tp=8.0), 5000, 2, 4000),
    "events 2 per fold, error 2, 5000, 2": (few_events(0.0021333, tp=2.0), 5000, 2, 4000),
    "left out: rare, 2 events, error 8, 5000, 2": (
        left_out("rare", 0.75, 0.0021333, 8.0),
        5000,
        2,
        6000,
    ),
    "left out: rare, 2 events, error 4, 5000, 2": (
        left_out("rare", 0.75, 0.0021333, 4.0),
        5000,
        2,
        4000,
    ),
    "left out: rare, 2 events, error 8, d 5, 5000, 2": (
        left_out("rare", 0.75, 0.0021333, 8.0, d=5),
        5000,
        2,
        4000,
    ),
    "left out: rare, 1 event, error 8, 5000, 2": (
        left_out("rare", 0.75, 0.0010667, 8.0),
        5000,
        2,
        6000,
    ),
    "left out: rare, 1 event, error 8, d 5, 5000, 2": (
        left_out("rare", 0.75, 0.0010667, 8.0, d=5),
        5000,
        2,
        4000,
    ),
    "left out: rare, 10 events, error 8, 5000, 2": (
        left_out("rare", 0.75, 0.0106667, 8.0),
        5000,
        2,
        6000,
    ),
    "left out: rare, 20 events, error 8, 5000, 2": (
        left_out("rare", 0.75, 0.0213333, 8.0),
        5000,
        2,
        6000,
    ),
    "left out: rare, 43 events, error 8, 5000, 2": (
        left_out("rare", 0.75, 0.0462222, 8.0),
        5000,
        2,
        6000,
    ),
    "left out: skewed 2.5, error 1, d 3, 5000, 2": (
        left_out("skewed", 0.6, 2.5, 1.0, d=3),
        5000,
        2,
        4000,
    ),
    "left out: skewed 2, error 2, 5000, 2": (left_out("skewed", 0.5, 2.0, 2.0), 5000, 2, 6000),
    "left out: skewed 1.5, error 2, 5000, 2": (
        left_out("skewed", 0.6, 1.5, 2.0, 0.5),
        5000,
        2,
        6000,
    ),
    "left out: skewed 1, error 2, 5000, 2": (left_out("skewed", 0.6, 1.0, 2.0), 5000, 2, 6000),
    "left out: skewed 2.5, SD .15, error 8, 5000, 2": (
        left_out("skewed", 0.5, 2.5, 8.0, 0.15),
        5000,
        2,
        6000,
    ),
    "left out: rare, 2 events, error 8, 50000, 2": (
        left_out("rare", 0.75, 0.0002133, 8.0),
        50000,
        2,
        1200,
    ),
    "left out: skewed 2.5, error 2, 50000, 2": (left_out("skewed", 0.5, 2.5, 2.0), 50000, 2, 1200),
    "left out: spike 25, error 8, 5000, 2": (left_out("spike", 0.5, 25.0, 8.0, 0.4), 5000, 2, 6000),
    "left out: spike 30, error 8, 5000, 2": (left_out("spike", 0.5, 30.0, 8.0, 0.4), 5000, 2, 6000),
    "left out: spike 35, error 8, 5000, 2": (left_out("spike", 0.5, 35.0, 8.0, 0.4), 5000, 2, 6000),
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
        Y = law.outcome(X, b, rng) if hasattr(law, "outcome") else b + sd * rng.normal(size=n)
        bh, p = b + tb * h, 1 / g + tp * h
        fold = rng.permutation(np.arange(n) % K)
        ic = A * p * (Y - bh) + bh
        se_hat = ic.std(ddof=1) / n**0.5
        seen = Y if limit > 0 else None
        t, s, k, lev, kept = np.empty(K), np.empty(K), 0, 0, []
        for v in range(K):
            te, tr = fold == v, fold != v
            Z = dictionary(X, tr, [A], te.sum(), abs(limit), seen)
            if Z is None:
                break
            S = (Z[tr] * A[tr][:, None]).T @ Z[tr] / tr.sum()
            t[v], V = third_order(
                Z[te], [(1, A[te], A[te] * (bh[te] - Y[te]), A[te] * p[te] - 1, S)]
            )
            kept.append((Z, te, tr))
            s[v], k, lev = V**0.5, Z.shape[1], leverage(Z, tr, [A], te.sum())
        if Z is None:
            out.append((0, 0, np.nan, np.nan, np.nan, np.nan, 1, 0))
            continue
        t, s = t / se_hat, s / se_hat
        over = abs(t.mean()) - z * s.mean() > DELTA
        fine = not over or limit <= 0 or all(readable(*f, [(1, A, bh, p)], Y) for f in kept)
        out.append(
            (
                (abs(t[0]) - DELTA) / s[0] > z,
                over and fine,
                t[0],
                s[0],
                k,
                lev,
                0,
                not fine,
            )
        )
    return out


def ordinary_law(n, rng, kind, shift, q):
    """pilot.py's covariates with a shifted treatment share and another kind of outcome."""
    X = rng.random((n, 5))
    C, wave = X - 0.5, 0.6 * np.sin(2 * np.pi * X[:, 3])
    g = 1 / (1 + np.exp(-(shift + 1.2 * C[:, 0] + 1.2 * C[:, 1] - C[:, 2] + wave)))
    A = (rng.random(n) < g) * 1.0
    mu = 1.5 * C[:, 0] + C[:, 1] - C[:, 2] + wave + 0.5 * C[:, 4] + 0.4 * A
    if kind == "normal":
        return X, A, mu + rng.normal(size=n)
    if kind == "binary":
        return X, A, (rng.random(n) < 1 / (1 + np.exp(-(q + mu)))) * 1.0
    if kind == "gamma":
        return X, A, np.exp(0.6 * mu) * rng.gamma(q, 1 / q, n)
    if kind == "lognormal":
        e = np.exp(q * rng.normal(size=n)) - np.exp(q**2 / 2)
        return X, A, mu + e / np.sqrt((np.exp(q**2) - 1) * np.exp(q**2))
    positive = rng.random(n) < 1 / (1 + np.exp(-mu))  # "zeros": half the outcomes are 0
    return X, A, positive * np.exp(q * rng.normal(size=n) + 0.3 * mu)


def power_one(a):
    """pilot.py's power law and learners, read with the default dictionary (both arms checked)."""
    learner, n, K, limit, seed, design, ate = a
    rng = np.random.default_rng([seed, n, K])
    X, A, Y = pilot.law(n, rng)[:3] if design is None else ordinary_law(n, rng, *design)
    fold = rng.permutation(np.arange(n) % K)
    out, gh, h1, h0 = [], np.empty(n), np.empty(n), np.empty(n)
    for v in range(K):
        te = fold == v
        ((gh[te], h1[te], h0[te]),) = pilot.nuisances(learner, X, A, Y, ~te, [X[te]])
    reads = [(1, A, h1, 1 / gh), (-1, 1 - A, h0, 1 / (1 - gh))][: 1 + ate]
    ic = sum(s * (B * p * (Y - m) + m) for s, B, m, p in reads)
    se, fine = ic.std(ddof=1) / n**0.5, True
    for v in range(K):
        te, tr = fold == v, fold != v
        Z = dictionary(X, tr, [r[1] for r in reads], te.sum(), limit, Y)
        if Z is None:
            return 0.0, np.inf, np.nan, True
        fine &= readable(Z, te, tr, reads, Y)
        arms = [
            (s, B[te], B[te] * (m - Y)[te], (B * p)[te] - 1, (Z[tr] * B[tr][:, None]).T @ Z[tr])
            for s, B, m, p in reads
        ]
        arms = [(*arm[:4], arm[4] / tr.sum()) for arm in arms]
        t, V = third_order(Z[te], arms)
        out.append((te.mean() * t / se, te.mean() * V**0.5 / se, Z.shape[1]))
    t, s, k = np.array(out).T
    return abs(t.sum()), DELTA + critical(K) * s.sum(), k.mean(), fine


def dependent_one(a):
    """Two folds whose learners react to the other fold, at the null boundary in every draw.

    Each error pair keeps its product and changes its ratio: ratio 6 makes the fold's standard
    error large, ratio 1 small. mode "react" picks ratio 1 when the other fold exceeds, which is
    the learner most likely to reject; "fixed" always uses 6; "random" flips a coin.
    """
    mode, n, R, seed = a
    rng, out, z = np.random.default_rng([seed, n]), [], critical(2)
    for _ in range(R):
        X = rng.random((n, 3))
        C = X - 0.5
        g = 1 / (1 + np.exp(-0.8 * (C[:, 0] + 0.6 * C[:, 1] - 0.4 * C[:, 2])))
        b, h = C[:, 0] + C[:, 1], np.sqrt(12) * C[:, 0]
        A = (rng.random(n) < g) * 1.0
        Y = b + rng.normal(size=n)
        se = np.sqrt((2.05 + 0.17) / n)
        root = np.sqrt(DELTA * se / 0.5)
        fold = rng.permutation(np.arange(n) % 2)

        def read(v, ratio):
            te, tr = fold == v, fold != v
            Z = dictionary(X, tr, [A], te.sum(), 0.07, Y)
            S = (Z[tr] * A[tr][:, None]).T @ Z[tr] / tr.sum()
            bh, p = b + root / ratio * h, 1 / g + root * ratio * h
            cs = root**2 * np.mean(g * h**2)
            t, V = third_order(Z[te], [(1, A[te], A[te] * (bh - Y)[te], (A * p)[te] - 1, S)])
            ic = A[te] * p[te] * (Y - bh)[te] + bh[te]
            return t, V**0.5, cs, ic

        wide = [read(v, 6.0) for v in (0, 1)]
        over = [(t - cs) / sd > z for t, sd, cs, _ in wide]
        pick = {"fixed": (0, 0), "react": (over[1], over[0]), "random": rng.random(2) < 0.5}[mode]
        got = [read(v, 1.0) if pick[v] else wide[v] for v in (0, 1)]
        t, sd, cs = (np.mean([g[i] for g in got]) for i in range(3))
        out.append((t - cs > z * sd, over[0]))
    return out


def reviewed_one(a):
    """75% of rows hold a level with rate q (None: lognormal, log SD 2.5) and all the error."""
    n, q, ate, frac, R, seed = a
    rng, out, mean, s2 = np.random.default_rng([seed, n]), [], q or 0.0, 6.25

    def draw(n, rng):
        r, A = (rng.random(n) < 0.75) * 1.0, (rng.random(n) < 0.5) * 1.0
        if q:
            e = (rng.random(n) < q) * 1.0
        else:
            e = np.exp(2.5 * rng.normal(size=n)) - np.exp(s2 / 2)
            e = 0.1 * e / np.sqrt((np.exp(s2) - 1) * np.exp(s2))
        return r, A, np.where(r == 1, e, rng.random(n) < 0.5)

    def arms(r, A, t):  # (sign, arm, bhat, 1/ghat); both arms push the bias the same way
        b = np.where(r == 1, mean, 0.5) + t * r
        return [(1, A, b, 2 + 8 * r)] + ([(-1, 1 - A, b, 2 - r * 8 / 9)] if ate else [])

    def ic(r, A, Y, t):
        return sum(s * (B * p * (Y - b) + b) for s, B, b, p in arms(r, A, t))

    size, big, t = 0.375 * (8 + 8 / 9 * ate), draw(2000000, np.random.default_rng(5)), 0.001
    for _ in range(40):
        t = 0.5 * t + 0.5 * frac * DELTA * ic(*big, t).std() / n**0.5 / size
    for _ in range(R):
        r, A, Y = draw(n, rng)
        se, L, fine = ic(r, A, Y, t).std(ddof=1) / n**0.5, arms(r, A, t), True
        fold, T, S = rng.permutation(np.arange(n) % 2), [], []
        for v in (0, 1):
            e, tr = fold == v, fold != v
            Z = dictionary(r[:, None], tr, [x[1] for x in L], e.sum(), 0.07, Y)
            if Z is None:
                break
            fine &= readable(Z, e, tr, L, Y)
            read = [
                (
                    s,
                    B[e],
                    B[e] * (b[e] - Y[e]),
                    B[e] * p[e] - 1,
                    (Z[tr] * B[tr][:, None]).T @ Z[tr] / tr.sum(),
                )
                for s, B, b, p in L
            ]
            h, V = third_order(Z[e], read)
            T.append(h)
            S.append(V**0.5)
        over = Z is not None and abs(np.mean(T)) > DELTA * se + critical(2) * np.mean(S)
        out.append((over and fine, over and not fine))
    return out


REVIEWED = [  # n, outcome rate, ATE, CS as a share of the boundary, draws
    (5000, 45 / 937.5, 0, 1.0, 6000),
    (5000, 45 / 937.5, 1, 1.0, 6000),
    (50000, 80 / 9375, 1, 0.96, 2000),
    (5000, None, 0, 1.0, 6000),
    (5000, None, 1, 0.8, 6000),
]
POWER = [
    ("ridge0.02", 5000, 2, 80),
    ("ridge0.05", 5000, 2, 80),
    ("knn2", 5000, 2, 80),
    ("knn4", 5000, 2, 80),
    ("ridge0.011", 50000, 2, 40),
    ("correct", 5000, 2, 80),
    ("ridge0.1", 5000, 10, 80),
]
DESIGNS = [  # learner, n, K, draws, (outcome, shift of the treatment logit, its parameter), ATE
    ("ridge0.05", 5000, 5, 200, ("normal", -1.2, 0), 1),
    ("ridge0.05", 2500, 2, 200, ("normal", -1.2, 0), 1),
    ("ridge0.05", 5000, 2, 200, ("normal", -2.0, 0), 1),
    ("ridge0.1", 5000, 10, 200, ("normal", 0.0, 0), 0),
    ("ridge0.05", 5000, 2, 200, ("gamma", 0.0, 4), 1),
    ("ridge0.05", 5000, 2, 200, ("gamma", 0.0, 2), 1),
    ("ridge0.05", 5000, 2, 200, ("gamma", 0.0, 1), 1),
    ("ridge0.05", 5000, 2, 200, ("lognormal", 0.0, 0.5), 1),
    ("ridge0.05", 5000, 2, 200, ("lognormal", 0.0, 0.7), 1),
    ("ridge0.05", 5000, 2, 200, ("zeros", 0.0, 0.7), 1),
    ("ridge0.1", 5000, 2, 200, ("binary", 0.0, -1.5), 1),
    ("ridge0.1", 5000, 2, 200, ("binary", 0.0, -2.5), 1),
    ("ridge0.1", 5000, 5, 200, ("binary", -1.2, -1.5), 1),
]


def main():
    if sys.argv[1] in ("power", "designs"):
        lines = [(*x, None, 1) for x in POWER] if sys.argv[1] == "power" else DESIGNS
        with ProcessPoolExecutor(4) as pool:
            for learner, n, K, R, design, ate in lines:
                jobs = [(learner, n, K, 0.07, s, design, ate) for s in range(R)]
                t, threshold, k, fine = np.array(list(pool.map(power_one, jobs))).T
                print(
                    f"{learner:10s} n {n} K {K} {design or ''} | statistic {t.mean():.2f} threshold "
                    f"{threshold.mean():.2f} | rejects {np.mean((t > threshold) & (fine > 0)):.2f} blocked {np.mean((t > threshold) & (fine == 0)):.2f} | k {np.nanmean(k):.1f}",
                    flush=True,
                )
        return
    if sys.argv[1] == "dependent":
        with ProcessPoolExecutor(4) as pool:
            for mode in ("fixed", "random", "react"):
                jobs = [(mode, 5000, 1500, s) for s in range(4)]
                o = np.array(sum(pool.map(dependent_one, jobs), []))
                print(
                    f"{mode:7s} fold {o[:, 1].mean():.4f} combined {o[:, 0].mean():.4f}", flush=True
                )
        return
    if sys.argv[1] == "reviewed":
        with ProcessPoolExecutor(4) as pool:
            for n, q, ate, frac, R in REVIEWED:
                jobs = [(n, q, ate, frac, R // 4, s) for s in range(4)]
                o = np.array(sum(pool.map(reviewed_one, jobs), []))
                print(
                    f"n {n} rate {q and round(q, 4)} ATE {ate} CS {DELTA * frac:.2f} SE | "
                    f"combined {o[:, 0].mean():.4f} blocked {o[:, 1].mean():.3f}",
                    flush=True,
                )
        return
    limit, names = float(sys.argv[1]), list(CELLS)[int(sys.argv[2]) : int(sys.argv[3])]
    with ProcessPoolExecutor(4) as pool:
        for name in names:
            start, R = time.time(), CELLS[name][3]
            o = np.array(sum(pool.map(run, [(name, limit, R // 4, s) for s in range(4)]), []))
            q = np.nanquantile(o[:, 2], [0.01, 0.5, 0.99])
            print(
                f"{name:44s} L {limit} | fold tail {o[:, 0].mean():.4f} (nominal "
                f"{0.025 / CELLS[name][2]:.4f}) combined {o[:, 1].mean():.4f} | T/SE 1,50,99% "
                f"{q[0]:.2f} {q[1]:.2f} {q[2]:.2f} s/SE {np.nanmean(o[:, 3]):.2f} | k {np.nanmean(o[:, 4]):.1f} "
                f"leverage {np.nanmedian(o[:, 5]):.3f} refused {o[:, 6].mean():.3f} blocked {o[:, 7].mean():.3f} | {time.time() - start:.0f}s",
                flush=True,
            )


if __name__ == "__main__":
    main()
