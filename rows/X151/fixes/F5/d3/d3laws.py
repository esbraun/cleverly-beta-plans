"""X151-F5 D3: the laws (one replicate's data), the truths, and the arm counts (plan section 6).

Laws (n = 2000; W ~ N(0, I_6) as S1's `_law`; Y ~ Bernoulli(expit(logit Q_bin(a, W))) with D2's
outcome law, no cluster effect):

- `mix` (k, hi, lo): D2's mix law. 100 clusters of 20 rows; k clusters drawn at random get
  propensity hi, the rest lo; the high-cluster indicator is the covariate `v`.
- `smooth` (gmin, b): logit g = logit(gmin) + b Phi(w0); the mirror: logit g = logit(1 - gmin)
  - b Phi(w0). No clusters, no `v`.
- `weighted`: the mix law at (30, 0.9, lo) with sampling weights w = exp(sig z) x (fac in the
  low clusters, 1 in the high ones), z ~ N(0, 1) iid, normalized to mean 1. The weights are
  independent of (W, Y^a), so the weighted truths equal the unweighted ones.
- `arm3`: arm 2 at p_high in the k = 30 high clusters and p_low in the rest, arms 0 and 1 split
  the remainder equally; Y ~ Bernoulli(expit(logit Q_bin(min(A, 1), W) + shift [A = 2])).
- `d2`: D2's own cell (`iid_equal100`, `ct_equal100`), drawn by `d2.point_draw`.

Truths: Gauss-Hermite quadrature (120 nodes in each of w0, w1, w3, the only covariates Q_bin and
g read) for every law but `d2`, whose truths are D2's `truths.json`. The quadrature replaces the
plan's "Monte Carlo before the run" with a more exact rule; it agrees with D2's Monte Carlo
truths to 3e-5 (declaration.md, "Truths").

Arm counts (plan section 6, item 5), on the fitted, bounded propensity the targeting uses
(`r.nuisance.bounded_propensity(bounds)`), and the same on the true propensity clipped to the same
bounds: for arm a, h = w / p_a over the rows with A = a; for the ATT, h = w p_1 / p_0 over the
control rows at the ATT bounds (`r.config.g_bounds_conditional`). Stored per arm: the Kish count
(sum h)^2 / sum h^2, the variance-share count (sum h^2)^2 / sum h^4, and the share of the arm's
rows whose bounded p_a sits at the lower bound; and the Kish count on 1/p_a alone, without the
sampling weights (`kishu`, the count control 4's mutation reads; equal to `kish` when w = 1).
"""
from __future__ import annotations

import json
import os
import sys

import numpy as np
import pandas as pd
from scipy.special import expit, logit
from scipy.stats import norm

HERE = os.path.dirname(os.path.abspath(__file__))
D2 = os.path.join(HERE, "..", "..", "F1", "d2")
S1 = os.path.join(HERE, "..", "..", "..", "studies", "S1-cluster-mass")
sys.path.insert(0, S1)
from _law import COV, Q_bin, g_true  # noqa: E402  (S1's law)

import d3cells as C  # noqa: E402

D2_TRUTHS = os.path.join(D2, "truths.json")
_D2 = {}


def _d2():
    """D2's driver and cells, imported once (they put D2's folder first on the path)."""
    if not _D2:
        sys.path.insert(0, D2)
        import cells as d2cells  # noqa: E402  (D2's cells.py)
        import d2  # noqa: E402
        _D2.update(d2=d2, cells={c["name"]: c for c in d2cells.build_cells()}, C=d2cells)
    return _D2


def _lq(a, W):
    p = Q_bin(a, W)
    return np.log(p / (1 - p))


def _clusters():
    return np.repeat(np.arange(C.J), C.M)


def _high(rng, k):
    h = np.zeros(C.J, bool)
    h[rng.permutation(C.J)[:k]] = True
    return h[_clusters()]


def draw(cell, rng):
    """One replicate: (frame, covariates, true per-arm propensity (n, K), arm values)."""
    law = cell["law"]; t = law["type"]
    if t == "d2":
        D = _d2(); d2cell = D["cells"][law["d2"]]
        d, cov, cl, w = D["d2"].point_draw(d2cell, rng)
        W = d[list(COV)].to_numpy()
        g = g_true(W) if d2cell["law"] == "iid" else expit(D["C"].CT_ALPHA * d["v"].to_numpy())
        return d, cov, np.column_stack([1 - g, g]), (0.0, 1.0)
    cl = _clusters(); n = cl.size
    W = rng.normal(size=(n, 6))
    d = pd.DataFrame(W, columns=list(COV)); cov = list(COV)
    if t in ("mix", "weighted", "arm3"):
        hv = _high(rng, law["k"])
        d["v"] = hv.astype(float); cov.append("v")
    if t in ("mix", "weighted"):
        g = np.where(hv, law["hi"], law["lo"])
        A = rng.binomial(1, g)
        lq = _lq(A, W)
        P = np.column_stack([1 - g, g]); arms = (0.0, 1.0)
    elif t == "smooth":
        s = norm.cdf(W[:, 0])
        g = expit(logit(1 - law["gmin"]) - law["b"] * s) if law["mirror"] else expit(logit(law["gmin"]) + law["b"] * s)
        A = rng.binomial(1, g)
        lq = _lq(A, W)
        P = np.column_stack([1 - g, g]); arms = (0.0, 1.0)
    elif t == "arm3":
        p2 = np.where(hv, law["p_high"], law["p_low"]); p1 = (1 - p2) / 2
        u = rng.random(n)
        A = np.where(u < p2, 2, np.where(u < p2 + p1, 1, 0))
        lq = np.where(A == 0, _lq(0, W), _lq(1, W)) + law["shift"] * (A == 2)
        P = np.column_stack([p1, p1, p2]); arms = (0.0, 1.0, 2.0)
    else:
        raise ValueError(t)
    d["A"] = A
    d["Y"] = rng.binomial(1, expit(lq)).astype(float)
    d["cl"] = cl
    if t == "weighted":
        w = np.exp(law["sig"] * rng.normal(size=n)) * np.where(hv, 1.0, law["fac"])
        d["w"] = w / w.mean()
    else:
        d["w"] = 1.0
    return d, cov, P, arms


# ------------------------------------------------------------------------------- truths
def _quad(nodes=120):
    pts, wts = np.polynomial.hermite_e.hermegauss(nodes)
    wts = wts / np.sqrt(2 * np.pi)
    w0, w1, w3 = pts[:, None, None], pts[None, :, None], pts[None, None, :]
    m = wts[:, None, None] * wts[None, :, None] * wts[None, None, :]

    def q(a, shift=0.0):
        return expit(-0.4 + 0.7 * a + 0.8 * w0 - 0.5 * w1 + 0.4 * a * w3 + shift)   # S1's Q_bin
    return w0, m, q


def law_truths(law):
    """Truths of one law, keyed by the library's estimand names."""
    if law["type"] == "d2":
        with open(D2_TRUTHS) as fh:
            T = json.load(fh)
        return dict(T[law["d2"].split("_")[0]])
    w0, m, q = _quad()
    p1, p0 = q(1), q(0)
    ey1, ey0 = float((m * p1).sum()), float((m * p0).sum())
    out = {"ate": ey1 - ey0, "ey1": ey1, "ey0": ey0}
    if law["type"] in ("mix", "weighted"):
        out["att"] = out["ate"]          # the propensity reads only cluster membership, independent of W
    elif law["type"] == "smooth":
        s = norm.cdf(w0)
        g = expit(logit(1 - law["gmin"]) - law["b"] * s) if law["mirror"] else expit(logit(law["gmin"]) + law["b"] * s)
        out["att"] = float((m * g * (p1 - p0)).sum() / (m * g).sum())
    elif law["type"] == "arm3":
        ey2 = float((m * q(1, law["shift"])).sum())
        out = {"ey[0.0]": ey0, "ey[1.0]": ey1, "ey[2.0]": ey2, "ate[1.0 vs 0.0]": ey1 - ey0,
               "ate[2.0 vs 0.0]": ey2 - ey0}
    return out


def truths_key(law):
    return json.dumps(law, sort_keys=True)


# ------------------------------------------------------------------------------- counts
def _kish(h):
    if h.size == 0:
        return np.nan, np.nan
    s2 = (h ** 2).sum()
    return float(h.sum() ** 2 / s2), float(s2 ** 2 / (h ** 4).sum())


def arm_counts(A, w, P, arms, Pc, lb, lbc):
    """Counts on one per-arm propensity matrix P (n, K), bounded; Pc at the ATT bounds (binary only).

    Returns {f"{stat}_a{j}": value} for arm index j (stat kish, kishu, vs, bs) and the ATT's `*_att`."""
    out = {}
    for j, a in enumerate(arms):
        m = A == a
        h = w[m] / P[m, j]
        out[f"kish_a{j}"], out[f"vs_a{j}"] = _kish(h)
        out[f"kishu_a{j}"] = _kish(1 / P[m, j])[0]      # sampling weights ignored (control 4's mutation)
        out[f"bs_a{j}"] = float(np.mean(P[m, j] <= lb * (1 + 1e-9))) if m.any() else np.nan
    if Pc is not None:
        m = A == arms[0]
        h = w[m] * Pc[m, 1] / Pc[m, 0]
        out["kish_att"], out["vs_att"] = _kish(h)
        out["bs_att"] = float(np.mean(Pc[m, 0] <= lbc * (1 + 1e-9))) if m.any() else np.nan
    return out


def _min(a, b):
    return np.nan if np.isnan(a) or np.isnan(b) else min(a, b)


def kappa(est, counts, arms):
    """The bounding count of an estimand (plan section 6 item 5) from one `arm_counts` dict.

    NaN (an arm with no rows) never reads as supported."""
    if est == "att":
        return counts["kish_att"]
    if est == "ey1":
        return counts["kish_a1"]
    if est == "ey0":
        return counts["kish_a0"]
    if est == "ate":
        return _min(counts["kish_a0"], counts["kish_a1"])
    if est.startswith("ey["):
        return counts[f"kish_a{arms.index(float(est[3:-1]))}"]
    if est.startswith("ate["):
        a, b = est[4:-1].split(" vs ")
        return _min(counts[f"kish_a{arms.index(float(a))}"], counts[f"kish_a{arms.index(float(b))}"])
    raise ValueError(est)
