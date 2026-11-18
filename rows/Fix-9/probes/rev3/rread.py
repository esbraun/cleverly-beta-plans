"""Rev 3 reading: the corrected log polygon with row-wise segments, vectorised.

rpoly(p, e, v, occ, lo=None, hi=None, kappa=None)

Per row i and bin b the *effective interval* is [e_b, e_{b+1}] intersected with the row's declared
support [lo_i, hi_i] (whole bins when no support is declared).  A bin is *active* for the row when
it is occupied in the grid sample, its effective interval has positive length, and p_ib > 0.
Adjacent active bins are *linked* unless kappa is given and their levels differ by more than kappa
log units.  A maximal run of linked bins is the row's segment.  Mass a learner puts on bins outside
the declared support is dropped and the row is rescaled to total mass 1 (support projection).

Inside a segment of 2+ bins the knots sit at the effective centres m_ib with values
c_ib = l_ib - phi(s_ib w_ib), l_ib = log(p_ib / w_ib); s_ib is the central secant of the knots for
an interior bin, the second secant for a segment end bin (the first one if the segment has 2 bins),
iterated to a fixed point.  log g is linear between adjacent knots and continues the end secant in
the end half-bins.  Each segment is rescaled to its total p.  An unlinked active bin reads p/w on
its effective interval.  An inactive bin reads 0 if p = 0 or it lies outside the support, and
p/w if it is an empty (unoccupied) bin.  Zero outside [e_0, e_B] and outside the declared support.
"""
import os
import numpy as np

_END = os.environ.get("RREAD_END", "nearest")


def phi(x):
    ax = np.maximum(np.abs(x) / 2, 1e-8)
    return np.where(np.abs(x) < 1e-6, x * x / 24.0, ax + np.log1p(-np.exp(-2 * ax)) - np.log(2 * ax))


def _ie(y0, y1, dx):
    """Integral of exp(linear from y0 to y1) over a length dx."""
    dy = y1 - y0
    with np.errstate(all="ignore"):
        out = np.where(np.abs(dy) > 1e-10, dx * (np.exp(y1) - np.exp(y0)) / dy, dx * np.exp(0.5 * (y0 + y1)))
    return np.where(dx > 0, out, 0.0)


def structure(p, e, occ, lo=None, hi=None, kappa=None, project=True, floor=1e-10):
    p = np.asarray(p, float)
    n, B = p.shape
    e = np.asarray(e, float)
    left = np.broadcast_to(e[:-1], (n, B)).copy()
    right = np.broadcast_to(e[1:], (n, B)).copy()
    if lo is not None:
        left = np.maximum(left, np.asarray(lo, float)[:, None])
    if hi is not None:
        right = np.minimum(right, np.asarray(hi, float)[:, None])
    w = np.clip(right - left, 0.0, None)
    insup = w > 0
    if project and (lo is not None or hi is not None):
        p = np.where(insup, p, 0.0)
        tot = p.sum(axis=1, keepdims=True)
        p = p / np.where(tot > 0, tot, 1.0)
    occ = np.asarray(occ, bool)[None, :]
    act = occ & insup & (p > floor)
    with np.errstate(all="ignore"):
        ell = np.where(act, np.log(np.where(act, p, 1.0) / np.where(w > 0, w, 1.0)), -np.inf)
    m = 0.5 * (left + right)
    link = act[:, :-1] & act[:, 1:]                       # (n, B-1): b linked to b+1
    if kappa is not None:
        with np.errstate(all="ignore"):
            link &= np.abs(ell[:, 1:] - ell[:, :-1]) <= kappa
    return p, w, m, left, right, act, ell, link


def knots(p, e, occ, lo=None, hi=None, kappa=None, project=True, iters=200, tol=1e-10, end=None,
          slope_rule="central", floor=1e-10):
    end = end or _END
    p, w, m, left, right, act, ell, link = structure(p, e, occ, lo, hi, kappa, project, floor)
    n, B = p.shape
    L = np.zeros((n, B), bool); R = np.zeros((n, B), bool)
    R[:, :-1] = link; L[:, 1:] = link
    # second-neighbour links, for the end rule
    R2 = np.zeros((n, B), bool); R2[:, :-2] = link[:, :-1] & link[:, 1:]
    L2 = np.zeros((n, B), bool); L2[:, 2:] = link[:, 1:] & link[:, :-1]
    dm = np.where(link, m[:, 1:] - m[:, :-1], 1.0)
    s = np.zeros((n, B))
    ellf = np.where(act, ell, 0.0)
    c_old = np.full((n, B), np.inf)
    todo = np.arange(n)
    passes = 0
    for passes in range(1, iters + 1):
        if todo.size == 0:
            break
        sub = s[todo]; wt = w[todo]; lk = link[todo]
        c = ellf[todo] - phi(sub * wt)
        t = np.where(lk, (c[:, 1:] - c[:, :-1]) / dm[todo], 0.0)
        k = todo.size
        tl = np.zeros((k, B)); tr = np.zeros((k, B)); tll = np.zeros((k, B)); trr = np.zeros((k, B))
        tl[:, 1:] = t; tr[:, :-1] = t; tll[:, 2:] = t[:, :-1]; trr[:, :-2] = t[:, 1:]
        if slope_rule == "central":
            interior = 0.5 * (tl + tr)
        elif slope_rule == "minmod":
            interior = np.where(np.sign(tl) == np.sign(tr), np.sign(tl) * np.minimum(np.abs(tl), np.abs(tr)), 0.0)
        else:
            raise ValueError(slope_rule)
        if end == "second":
            start_, stop_ = np.where(R2[todo], trr, tr), np.where(L2[todo], tll, tl)
        else:
            start_, stop_ = tr, tl
        Lt, Rt = L[todo], R[todo]
        s[todo] = np.where(Lt & Rt, interior, np.where(Rt, start_, np.where(Lt, stop_, 0.0)))
        change = np.max(np.abs(c - c_old[todo]), axis=1) if B else np.zeros(k)
        c_old[todo] = c
        todo = todo[change > tol]
    c = np.where(act, ellf - phi(s * w), -np.inf)
    t = np.where(link, (np.where(act[:, 1:], c[:, 1:], 0) - np.where(act[:, :-1], c[:, :-1], 0)) / dm, 0.0)
    # edge values of each bin's log polygon (before segment scale)
    tl = np.zeros((n, B)); tr = np.zeros((n, B))
    tl[:, 1:] = t; tr[:, :-1] = t
    multi = L | R
    # slope used on the left half and on the right half of each bin
    sl_left = np.where(L, tl, np.where(R, tr, 0.0))
    sl_right = np.where(R, tr, np.where(L, tl, 0.0))
    cc = np.where(act, c, 0.0)
    yl = cc - sl_left * (m - left)
    yr = cc + sl_right * (right - m)
    seg_int = _ie(yl, cc, m - left) + _ie(cc, yr, right - m)
    # segment ids: new segment wherever not linked to the left
    sid = np.cumsum(~L, axis=1) - 1
    rows = np.repeat(np.arange(n), B)
    nseg = sid.max() + 1 if sid.size else 0
    tot_int = np.zeros((n, nseg)); tot_p = np.zeros((n, nseg))
    np.add.at(tot_int, (rows, sid.ravel()), np.where(multi, seg_int, 0.0).ravel())
    np.add.at(tot_p, (rows, sid.ravel()), np.where(multi, p, 0.0).ravel())
    with np.errstate(all="ignore"):
        shift = np.log(tot_p) - np.log(tot_int)
    shift = np.where(np.isfinite(shift), shift, 0.0)
    scale = np.take_along_axis(shift, sid, axis=1)
    return dict(p=p, w=w, m=m, left=left, right=right, act=act, multi=multi, c=cc + scale,
                sl_left=sl_left, sl_right=sl_right, passes=passes, occ=np.asarray(occ, bool))


def evaluate(K, e, v):
    v = np.asarray(v, float)
    n, B = K["p"].shape
    e = np.asarray(e, float)
    idx = np.clip(np.searchsorted(e, v, side="right") - 1, 0, B - 1)
    r = np.arange(n)
    inside = (v >= e[0]) & (v <= e[-1])
    left, right, m = K["left"][r, idx], K["right"][r, idx], K["m"][r, idx]
    insup = (v >= left) & (v <= right) & (right > left)
    multi = K["multi"][r, idx]
    c = K["c"][r, idx]
    slope = np.where(v >= m, K["sl_right"][r, idx], K["sl_left"][r, idx])
    with np.errstate(all="ignore"):
        poly = np.exp(c + slope * (v - m))
        flat = K["p"][r, idx] / np.where(right > left, right - left, 1.0)
    out = np.where(multi, poly, flat)
    return np.where(inside & insup, np.where(np.isfinite(out), out, 0.0), 0.0)


def rpoly(p, e, v, occ, lo=None, hi=None, kappa=None, block=None, **kw):
    """Row-blocked: every step is row-wise, so blocks of rows give the same values."""
    p = np.asarray(p, float); n, B = p.shape
    block = block or max(1, int(2_000_000 // max(B, 1)))
    out = np.empty(n)
    v = np.asarray(v, float)
    for s in range(0, n, block):
        sl = slice(s, min(n, s + block))
        out[sl] = evaluate(knots(p[sl], e, occ, None if lo is None else np.asarray(lo)[sl],
                                 None if hi is None else np.asarray(hi)[sl], kappa, **kw), e, v[sl])
    return out


def bin_masses(K):
    """Mass of each bin under the reading (for checks)."""
    yl = K["c"] - K["sl_left"] * (K["m"] - K["left"])
    yr = K["c"] + K["sl_right"] * (K["right"] - K["m"])
    poly = _ie(yl, K["c"], K["m"] - K["left"]) + _ie(K["c"], yr, K["right"] - K["m"])
    return np.where(K["multi"], poly, K["p"])
