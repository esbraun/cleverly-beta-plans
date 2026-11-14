"""Fix-9 scratch: the representation error of a binned density ratio with exact bin masses.

No learner and no TMLE: each row's bin probabilities are the exact masses of N(c(W), s^2) on
the grid, so the only error left in r_n is how the grid and the evaluation turn bin masses into
a density at a point.  Prints, per (n, policy, candidate), the empirical L2 error of the ratio
at the observed doses over the efficiency bound (= SD((r_n - r0)(Y - Q0)) / bound, since
Var(Y | A, W) = 1), its median over draws, and the ratio at the sample maximum.
"""
from __future__ import annotations

import json
import math
import sys

import numpy as np
from scipy.stats import norm

sys.path.insert(0, "/tmp/claude-0/fix9-plan")
import law  # noqa: E402

from cleverly.learners.density import bin_edges, default_density_bins  # noqa: E402

TRUNC = len(sys.argv) > 2 and sys.argv[2] == "1" and sys.argv[0].endswith("repr_h.py")


def oracle_k(n):
    return math.ceil(320 * (n / 2000.0) ** (2.0 / 3.0))


def refined_edges(a, k, m_min=10):
    """Equal-mass edges, then each outer bin halved by mass until it holds <= 2 m_min rows."""
    e = bin_edges(a, k)
    n = a.size
    lo_extra, hi_extra = [], []
    mass = 1.0 / k
    while mass * n > 2 * m_min:
        mass /= 2.0
        hi_extra.append(np.quantile(a, 1.0 - mass))
        lo_extra.append(np.quantile(a, mass))
    out = np.unique(np.concatenate([e, lo_extra, hi_extra]))
    return out


def bin_probs(edges, c, truncated):
    lo_s, hi_s = (law.LO, law.HI) if truncated else (-np.inf, np.inf)
    inner = edges[1:-1]
    F = norm.cdf((inner[None, :] - c[:, None]) / law.SIGMA)
    Flo = norm.cdf((lo_s - c) / law.SIGMA)[:, None]
    Fhi = norm.cdf((hi_s - c) / law.SIGMA)[:, None]
    cdf = np.column_stack([Flo, np.clip(F, Flo, Fhi), Fhi])
    p = np.diff(cdf, axis=1) / (Fhi - Flo)
    return np.clip(p, 1e-300, None)


def step_density(p, edges, v):
    w = np.diff(edges)
    idx = np.clip(np.digitize(v, edges) - 1, 0, w.size - 1)
    inside = (v >= edges[0]) & (v <= edges[-1])
    rows = np.arange(p.shape[0])
    return np.where(inside, p[rows, idx] / w[idx], 0.0)


def loglinear_density(p, edges, v):
    """Piecewise log-linear through (centre_b, log p_b / w_b), linear tails, renormalised."""
    w = np.diff(edges)
    m = 0.5 * (edges[:-1] + edges[1:])
    ell = np.log(p / w[None, :])
    # knots: e0, m_0..m_{B-1}, e_B; values at e0, eB by linear extension of the end segments
    s_lo = (ell[:, 1] - ell[:, 0]) / (m[1] - m[0])
    s_hi = (ell[:, -1] - ell[:, -2]) / (m[-1] - m[-2])
    x = np.concatenate([[edges[0]], m, [edges[-1]]])
    y = np.column_stack(
        [ell[:, 0] - s_lo * (m[0] - edges[0]), ell, ell[:, -1] + s_hi * (edges[-1] - m[-1])]
    )
    # normaliser: sum over segments of int exp(linear)
    dx = np.diff(x)[None, :]
    y0, y1 = y[:, :-1], y[:, 1:]
    dy = y1 - y0
    mx = np.maximum(y0, y1)
    with np.errstate(over="ignore", invalid="ignore", divide="ignore"):
        seg = np.where(
            np.abs(dy) > 1e-10,
            dx * (np.exp(y1 - mx) - np.exp(y0 - mx)) / dy,
            dx * np.exp(0.5 * (y0 + y1) - mx),
        )
    big = mx.max(axis=1, keepdims=True)
    logz = big[:, 0] + np.log(np.sum(seg * np.exp(mx - big), axis=1))
    # evaluate
    j = np.clip(np.searchsorted(x, v, side="right") - 1, 0, x.size - 2)
    rows = np.arange(p.shape[0])
    t = (v - x[j]) / (x[j + 1] - x[j])
    val = y[rows, j] + t * (y[rows, j + 1] - y[rows, j])
    inside = (v >= edges[0]) & (v <= edges[-1])
    return np.where(inside, np.exp(val - logz), 0.0)


def ratio(dens, policy, a):
    if policy == "shift":
        num = dens(a - law.DELTA)
        if TRUNC:
            num = num * (a <= law.HI)
    else:  # Scale(1.25), uncapped: r = g(a/f)/f / g(a)
        f = 1.25
        num = dens(a / f) / f
    den = dens(a)
    out = np.where(den > 0, num / np.where(den > 0, den, 1.0), 0.0)
    if TRUNC and policy == "shift":
        out = out + (a > law.HI - law.DELTA)
    return out


def r_true(policy, a, w1, w2):
    if policy == "shift":
        return law.r0(a, w1, w2, TRUNC)
    c = law.c_of(w1, w2)
    f = 1.25
    return norm.pdf((a / f - c) / law.SIGMA) / f / norm.pdf((a - c) / law.SIGMA)


def bound(policy):
    # efficiency SD for the scale policy by MC
    if policy == "shift":
        return json.load(open("/tmp/claude-0/fix9-plan/truth.json"))[str(int(TRUNC))][1]
    f = law.draw(2_000_000, 7)
    w1, w2, a, y = (f[k].to_numpy(float) for k in ("W1", "W2", "A", "Y"))
    curve = r_true("scale", a, w1, w2) * (y - law.q0(a, w1, w2)) + law.q0(1.25 * a, w1, w2)
    return float(curve.std())


import mm, grids
CANDIDATES = {
    "MM_hybrid20": (lambda a, n: grids.hybrid_edges(a, default_density_bins(n), 20), mm.mm_density),
    "MM_hybrid20_w05": (lambda a, n: grids.hybrid_edges(a, default_density_bins(n), 20, 0.5), mm.mm_density),
    "MM_default": (lambda a, n: bin_edges(a, default_density_bins(n)), mm.mm_density),
    "MM_refined20": (lambda a, n: refined_edges(a, default_density_bins(n), 20), mm.mm_density),
    "TI20_loglin_refined": (lambda a, n: refined_edges(a, default_density_bins(n), 20), loglinear_density),
    "S0_step_default": (lambda a, n: bin_edges(a, default_density_bins(n)), step_density),
    "S1_step_oracleK": (lambda a, n: bin_edges(a, oracle_k(n)), step_density),
    "T0_step_refined": (lambda a, n: refined_edges(a, default_density_bins(n)), step_density),
    "I0_loglin_default": (lambda a, n: bin_edges(a, default_density_bins(n)), loglinear_density),
    "TI_loglin_refined": (lambda a, n: refined_edges(a, default_density_bins(n)), loglinear_density),
    "TI5_loglin_refined_m5": (
        lambda a, n: refined_edges(a, default_density_bins(n), 5), loglinear_density),
}


def main():
    policy = sys.argv[1]
    b = bound(policy)
    for n in (2_000, 8_000, 32_000, 128_000):
        if n == 128_000: CANDIDATES.pop("S1_step_oracleK", None)
        draws = 6 if n <= 32_000 else 3
        res = {k: [] for k in CANDIDATES}
        mx = {k: [] for k in CANDIDATES}
        for d in range(draws):
            f = law.draw(n, 777 * n + d, TRUNC)
            w1, w2, a = (f[k].to_numpy(float) for k in ("W1", "W2", "A"))
            c = law.c_of(w1, w2)
            rt = r_true(policy, a, w1, w2)
            top = int(np.argmax(a))
            for name, (grid, dens) in CANDIDATES.items():
                e = grid(a, n)
                p = bin_probs(e, c, TRUNC)
                rn = ratio(lambda v: dens(p, e, v), policy, a)
                res[name].append(float(np.sqrt(np.mean((rn - rt) ** 2)) / b))
                mx[name].append((float(rn[top]), float(rt[top])))
        for name in CANDIDATES:
            print(json.dumps(dict(policy=policy, trunc=int(TRUNC), n=n, cand=name,
                                  gap_median=round(float(np.median(res[name])), 4),
                                  gap_max=round(float(np.max(res[name])), 4),
                                  at_max=[round(x, 3) for x in mx[name][0]])), flush=True)


if __name__ == "__main__":
    main()
