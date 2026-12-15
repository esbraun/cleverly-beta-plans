"""X151-F5 D5: the counts of plan 6b.3 and 6b.5, and the twin test's constancy flag.

D5 is D4's `d4laws.py` with one change (declaration.md "What changed from D4"): the ATT label
count is the pooled count of the one-epsilon contrast submodel (plan 6b.2, addendum), stored as
`vs_attpool` (row) and `vscl_attpool` (cluster sums, report-only), and `label_factor` reads it
for the ATT's c_lab. The ATT's c_fac stays on the control-block count `vs_att` (`vscl_att` when
clustered).

The laws, the draw and the truths are D3's (`d3laws.draw`, `d3laws.law_truths`); D5 adds no law.
W_w1 is D3's mix law at (30, 0.9, 0.05), the W law's propensity without sampling weights.

Per arm, on a weight vector h over the arm's rows (declaration.md "Stored per fit"):

- vs = (sum h^2)^2 / sum h^4 (the row count; `arm_variance_share` of plan 6b.7 item 1);
- vs_cl = (sum h^2)^2 / sum_g (sum_{i in g} h_i^2)^2, over the fit's clusters (clustered fits);
- kish = (sum h)^2 / sum h^2;
- bs, the share of the arm's rows whose bounded propensity sits at the bound;
- um, the share of the unbounded h^2 mass the bound removes, (sum h_u^2 - sum h_b^2) / sum h_u^2,
  with h_u on the raw (unbounded) fitted propensity;
- sw, the sigma-weighted count (sum h^2 s^2)^2 / sum h^4 s^4, with s^2 = Qbar_a (1 - Qbar_a) from
  the initial outcome fit (6b.5);
- wd, the derived weighted count -1 / relbias, relbias = -2 sum w^3 k^4 / (sum w k^2 sum w^2 k^2)
  + sum w^2 k^4 / (sum w k^2)^2, with k = h / w (6b.7 item 3). It equals vs when w = 1.

The arm weights: h = w / g_a on the rows with A = a, at the mean bounds; for the ATT, h = w g / (1 - g)
on the control rows at the ATT bounds (`r.config.g_bounds_conditional`). For an estimand the
counts are the minimum over the arms it involves (6b.3): `est_count`.

The pooled ATT count. The ATT fits one epsilon on the contrast column H, 1/p on the treated rows
and -g / ((1 - g) p) on the control rows (p the treated share), so its fluctuation's summed
squared leverage runs over both blocks. With sampling weights the treated h is w and the control h
is w g / (1 - g) (the 1/p scale cancels), and

    vs_attpool = (sum_t w^2 + S_c)^2 / (sum_t w^4 + Q_c),   S_c = sum_c h^2, Q_c = sum_c h^4,

which is (n_t + S_c)^2 / (n_t + Q_c) unweighted. Unweighted it is at least vs_att exactly when
n_t + 2 S_c >= vs_att (so not always: with rare treatment and flat control odds it is near n_t,
below vs_att near n_c), and it falls back towards vs_att when one control row dominates S_c and
Q_c relative to n_t.
"""
from __future__ import annotations

import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "d3"))
import d3laws as L3  # noqa: E402

draw = L3.draw
law_truths = L3.law_truths
STATS = ("vs", "vscl", "kish", "bs", "um", "sw", "wd")


def _vs(h):
    s2 = (h ** 2).sum()
    return float(s2 ** 2 / (h ** 4).sum())


def _vscl(h, cl):
    _, inv = np.unique(cl, return_inverse=True)
    g = np.bincount(inv, weights=h ** 2)
    return float((h ** 2).sum() ** 2 / (g ** 2).sum())


def arm_block(hb, hu, w, s2, cl, at_bound):
    """The STATS of one arm. hb, hu: bounded and unbounded h (sampling weights in); w: the arm's
    sampling weights; s2: Qbar (1 - Qbar) per row; cl: cluster ids or None; at_bound: bool per row."""
    if hb.size == 0:
        return {k: np.nan for k in STATS}
    k = hb / w
    a, b, c = (w * k ** 2).sum(), (w ** 2 * k ** 2).sum(), (w ** 2 * k ** 4).sum()
    relbias = -2 * (w ** 3 * k ** 4).sum() / (a * b) + c / a ** 2
    return {"vs": _vs(hb), "vscl": _vscl(hb, cl) if cl is not None else np.nan,
            "kish": float(hb.sum() ** 2 / (hb ** 2).sum()), "bs": float(np.mean(at_bound)),
            "um": float(((hu ** 2).sum() - (hb ** 2).sum()) / (hu ** 2).sum()),
            "sw": float(((hb ** 2 * s2).sum()) ** 2 / (hb ** 4 * s2 ** 2).sum()),
            "wd": float(-1 / relbias) if relbias < 0 else np.inf}


def _h(A, w, Pb, Pu, arms, j, att):
    if att:
        m = A == arms[0]
        return m, w[m] * Pb[m, 1] / Pb[m, 0], w[m] * Pu[m, 1] / Pu[m, 0]
    m = A == arms[j]
    return m, w[m] / Pb[m, j], w[m] / Pu[m, j]


def att_pooled(A, w, hc, mc, arms, cl):
    """The pooled ATT counts: vs and vs_cl of the contrast column's h over both blocks, w on the
    treated rows (A = arms[1]) and the control-block h `hc` on the rows `mc`."""
    mt = A == arms[1]
    h = np.concatenate([w[mt], hc])
    if mt.sum() == 0 or hc.size == 0:
        return {"vs_attpool": np.nan, "vscl_attpool": np.nan}
    return {"vs_attpool": _vs(h),
            "vscl_attpool": _vscl(h, np.concatenate([cl[mt], cl[mc]])) if cl is not None else np.nan}


def all_counts(A, w, P, Pc, Praw, arms, cl, lb, lbc, Qbar=None):
    """Every arm's STATS on the bounded propensity P (n, K) (Pc at the ATT bounds, binary only) and
    the raw propensity Praw; plus, per contrast of arms (j0, j1), the share-weighted and the pooled-H
    counts. Returns {f"{stat}_a{j}", f"{stat}_att", f"csw_{j1}v{j0}", f"cpool_{j1}v{j0}",
    f"share_{j1}v{j0}"}, and with Pc the pooled ATT counts "vs_attpool" and "vscl_attpool"
    (`att_pooled`). Qbar: {arm value: initial outcome fit on [0, 1]} or None (sw left NaN)."""
    out = {}
    s2arm = {}
    for j, a in enumerate(arms):
        m, hb, hu = _h(A, w, P, Praw, arms, j, False)
        s2 = Qbar[a][m] * (1 - Qbar[a][m]) if Qbar is not None else np.ones(m.sum())
        st = arm_block(hb, hu, w[m], s2, cl[m] if cl is not None else None, P[m, j] <= lb * (1 + 1e-9))
        if Qbar is None:
            st["sw"] = np.nan
        out.update({f"{k}_a{j}": v for k, v in st.items()})
        s2arm[j] = (hb, s2)
    if Pc is not None:
        m, hb, hu = _h(A, w, Pc, Praw, arms, 0, True)
        s2 = Qbar[arms[0]][m] * (1 - Qbar[arms[0]][m]) if Qbar is not None else np.ones(m.sum())
        st = arm_block(hb, hu, w[m], s2, cl[m] if cl is not None else None, Pc[m, 0] <= lbc * (1 + 1e-9))
        if Qbar is None:
            st["sw"] = np.nan
        out.update({f"{k}_att": v for k, v in st.items()})
        out.update(att_pooled(A, w, hb, m, arms, cl))
    for j1 in range(1, len(arms)):
        j0 = 0
        (h1, s1), (h0, s0) = s2arm[j1], s2arm[j0]
        if h1.size == 0 or h0.size == 0:
            out[f"csw_{j1}v{j0}"] = out[f"cpool_{j1}v{j0}"] = out[f"share_{j1}v{j0}"] = np.nan
            continue
        S1, S0 = (h1 ** 2 * s1).sum(), (h0 ** 2 * s0).sum()
        s = S1 / (S1 + S0)
        out[f"share_{j1}v{j0}"] = float(s)
        out[f"csw_{j1}v{j0}"] = float(1 / (s / out[f"vs_a{j1}"] + (1 - s) / out[f"vs_a{j0}"]))
        out[f"cpool_{j1}v{j0}"] = _vs(np.concatenate([h1, h0]))
    return out


def est_arms(est, arms):
    """('att',) for the ATT, (j,) for an arm mean, (j0, j1) for a contrast j1 vs j0."""
    arms = list(arms)
    if est == "att":
        return ("att",)
    if est in ("ey1", "ey0"):
        return (arms.index(1.0 if est == "ey1" else 0.0),)
    if est == "ate":
        return (0, 1)
    if est.startswith("ey["):
        return (arms.index(float(est[3:-1])),)
    if est.startswith("ate["):
        a, b = est[4:-1].split(" vs ")
        return (arms.index(float(b)), arms.index(float(a)))
    raise ValueError(est)


def est_count(est, counts, arms, stat="vs", prefix="", agg=min):
    """The count of an estimand: the minimum (agg) of `stat` over the arms it involves; NaN (an arm
    with no rows) never reads as a count."""
    keys = [f"{prefix}{stat}_att" if j == "att" else f"{prefix}{stat}_a{j}" for j in est_arms(est, arms)]
    vals = [float(counts[k]) for k in keys]
    return np.nan if any(np.isnan(v) for v in vals) else agg(vals)


def label_factor(est, counts, arms, clustered, prefix=""):
    """(c_lab, c_fac). c_fac: the row vs of the bounding arm, vs_cl for a clustered fit; for the ATT
    the control block's (vs_att, vscl_att), as in D4. c_lab: the row vs of the bounding arm, except
    for the ATT, whose c_lab is the pooled row count vs_attpool on every fit (plan 6b.2 addendum);
    the df cap reads c_lab."""
    c_row = est_count(est, counts, arms, "vs", prefix)
    c_fac = est_count(est, counts, arms, "vscl", prefix) if clustered else c_row
    c_lab = float(counts[f"{prefix}vs_attpool"]) if est == "att" else c_row
    return c_lab, c_fac


def const_within_clusters(A, cl):
    """True when every cluster of two or more rows holds a single treatment value (6b.7 item 7)."""
    A = np.asarray(A, float); cl = np.asarray(cl)
    _, inv, cnt = np.unique(cl, return_inverse=True, return_counts=True)
    lo = np.full(cnt.size, np.inf); hi = np.full(cnt.size, -np.inf)
    np.minimum.at(lo, inv, A); np.maximum.at(hi, inv, A)
    big = cnt >= 2
    return bool(np.all(lo[big] == hi[big]))


def true_counts(A, w, P_true, arms, cl, bounds, bounds_c):
    """vs and vs_cl per arm on the true propensity clipped to the fit's bounds (no Qbar, no raw)."""
    lb, ub = bounds
    T = np.clip(P_true, lb, ub)
    Tc = np.clip(P_true, *bounds_c) if len(arms) == 2 else None
    c = all_counts(A, w, T, Tc, T, arms, cl, lb, bounds_c[0])
    return {f"t_{k}": v for k, v in c.items() if k.split("_")[0] in ("vs", "vscl")}


def auto_bounds(w):
    """The library's default bounds (`resolve_g_bounds("auto", Kish n)`): mean and ATT."""
    from cleverly.utils.bounds import resolve_g_bounds
    n_eff = float(w.sum() ** 2 / (w ** 2).sum())
    return resolve_g_bounds("auto", n_eff), resolve_g_bounds("auto", n_eff, for_att=True)
