"""Readings of per-row bin probabilities p (n, B) on edges e at values v (n,)."""
import numpy as np
import mm


def step(p, e, v):
    w = np.diff(e)
    idx = np.clip(np.digitize(v, e) - 1, 0, w.size - 1)
    inside = (v >= e[0]) & (v <= e[-1])
    return np.where(inside, p[np.arange(p.shape[0]), idx] / w[idx], 0.0)


def phi(x):
    """log(sinh(x/2)/(x/2)): log average over a bin of exp(s(a-m)) for x = s w."""
    ax = np.maximum(np.abs(x) / 2, 1e-8)
    return np.where(np.abs(x) < 1e-6, x * x / 24.0, ax + np.log1p(-np.exp(-2 * ax)) - np.log(2 * ax))


def _ell(p, e):
    w = np.diff(e)
    with np.errstate(all="ignore"):
        return np.log(np.clip(p, 1e-300, None) / w[None, :])


def _limit(sec, kind):
    if kind == "minmod":
        return mm.minmod(sec[:, :-1], sec[:, 1:])
    if kind == "mc":   # monotonized central
        a, b = sec[:, :-1], sec[:, 1:]
        c = 0.5 * (a + b)
        same = np.sign(a) == np.sign(b)
        mag = np.minimum(np.minimum(2 * np.abs(a), 2 * np.abs(b)), np.abs(c))
        return np.where(same, np.sign(c) * mag, 0.0)
    if kind == "central":
        return 0.5 * (sec[:, :-1] + sec[:, 1:])
    raise ValueError(kind)


def slopes_v2(p, e, iters=4, limiter="minmod", outer="inner", correct=True):
    w = np.diff(e)
    m = 0.5 * (e[:-1] + e[1:])
    ell = _ell(p, e)
    B = w.size
    s = np.zeros_like(ell)
    for it in range(iters + 1 if correct else 1):
        c = ell - (phi(s * w[None, :]) if correct else 0.0)
        sec = np.diff(c, axis=1) / np.diff(m)[None, :]          # t_b between b and b+1
        s = np.zeros_like(c)
        s[:, 1:-1] = _limit(sec, limiter)
        if B >= 3:
            if outer == "inner":                                  # linear log tail from inner secant
                s[:, 0] = sec[:, 1]
                s[:, -1] = sec[:, -2]
            else:
                s[:, 0] = mm.minmod(sec[:, 0], sec[:, 1])
                s[:, -1] = mm.minmod(sec[:, -1], sec[:, -2])
    with np.errstate(all="ignore"):
        s = np.where(np.isfinite(s), s, 0.0)
    return s


def v2(p, e, v, **kw):
    with np.errstate(all="ignore"):
        return mm.mm_density(p, e, v, s=slopes_v2(p, e, **kw))


def lfp(p, e, v):
    import repr as R
    with np.errstate(all="ignore"):
        return R.loglinear_density(np.clip(p, 1e-300, None), e, v)


def segment_slopes(p, e, occupied, iters=4, limiter="minmod"):
    """Slopes with segment ends: bins with no observation get slope 0 and split the grid into
    segments; inside a segment the interior bins use the limiter on bin-average-corrected secants,
    the end bins of a segment of 3+ bins use the nearest inner secant, a 2-bin segment uses its one
    secant, a 1-bin segment slope 0."""
    w = np.diff(e)
    m = 0.5 * (e[:-1] + e[1:])
    ell = _ell(p, e)
    B = w.size
    occ = np.asarray(occupied, bool)
    # segment id per bin
    starts = []
    b = 0
    while b < B:
        if not occ[b]:
            b += 1; continue
        b2 = b
        while b2 < B and occ[b2]:
            b2 += 1
        starts.append((b, b2))
        b = b2
    s = np.zeros_like(ell)
    for _ in range(iters + 1):
        c = ell - phi(s * w[None, :])
        sec = np.diff(c, axis=1) / np.diff(m)[None, :]
        s_new = np.zeros_like(ell)
        for b0, b1 in starts:
            L = b1 - b0
            if L == 1:
                continue
            if L == 2:
                s_new[:, b0] = sec[:, b0]; s_new[:, b0 + 1] = sec[:, b0]
                continue
            seg = sec[:, b0:b1 - 1]                       # L-1 secants
            s_new[:, b0 + 1:b1 - 1] = _limit(seg, limiter)
            s_new[:, b0] = seg[:, 1]
            s_new[:, b1 - 1] = seg[:, -2]
        s = s_new
    with np.errstate(all="ignore"):
        return np.where(np.isfinite(s), s, 0.0)


def v4(p, e, v, occupied, limiter="minmod"):
    with np.errstate(all="ignore"):
        return mm.mm_density(p, e, v, s=segment_slopes(p, e, occupied, limiter=limiter))


def _segments(occ):
    out, b, B = [], 0, occ.size
    while b < B:
        if not occ[b]:
            b += 1; continue
        b2 = b
        while b2 < B and occ[b2]:
            b2 += 1
        out.append((b, b2)); b = b2
    return out


def slfp(p, e, v, occupied, tail="inner", corrected=False):
    """Segmented log frequency polygon: inside each occupied segment of 2+ bins, log density is
    linear between bin centres through l_b = log(p_b/w_b); in the segment's end half-bins it is
    extended with the nearest inner secant (tail='inner') or the end secant (tail='outer'); empty
    bins and one-bin segments read p_b/w_b.  Not mass preserving; not renormalised."""
    w = np.diff(e); m = 0.5 * (e[:-1] + e[1:]); B = w.size
    ell = _ell(p, e)
    if corrected:   # knots at the bin-average-corrected levels c_b = l_b - phi(s_b w_b)
        sl = segment_slopes(p, e, occupied, iters=20, limiter="central")
        with np.errstate(all="ignore"):
            ell = np.where(np.isfinite(ell), ell - phi(sl * w[None, :]), ell)
    rows = np.arange(p.shape[0])
    idx = np.clip(np.digitize(v, e) - 1, 0, B - 1)
    inside = (v >= e[0]) & (v <= e[-1])
    out = ell[rows, idx].copy()
    seg_of = -np.ones(B, int); segs = _segments(np.asarray(occupied, bool))
    for k, (b0, b1) in enumerate(segs):
        seg_of[b0:b1] = k
    with np.errstate(all="ignore"):
        sec = np.diff(ell, axis=1) / np.diff(m)[None, :]
        for k, (b0, b1) in enumerate(segs):
            L = b1 - b0
            if L < 2:
                continue
            sel = (idx >= b0) & (idx < b1)
            if not sel.any():
                continue
            r, j, x = rows[sel], idx[sel], v[sel]
            right = x >= m[j]
            # neighbour knot index
            jn = np.where(right, j + 1, j - 1)
            interior = (jn >= b0) & (jn < b1)
            jn_c = np.clip(jn, b0, b1 - 1)
            lo = np.minimum(j, jn_c); 
            slope_int = sec[r, np.clip(lo, 0, B - 2)]
            # end half-bins
            if tail == "inner" and L >= 3:
                s_lo, s_hi = sec[r, b0 + 1], sec[r, b1 - 3]
            else:
                s_lo, s_hi = sec[r, b0], sec[r, b1 - 2]
            slope_end = np.where(j == b0, s_lo, s_hi)
            slope = np.where(interior, slope_int, slope_end)
            out[sel] = ell[r, j] + slope * (x - m[j])
        res = np.exp(out)
    return np.where(inside, np.where(np.isfinite(res), res, 0.0), 0.0)


def _int_exp_lin(y0, y1, dx):
    """Integral over an interval of length dx of exp(linear from y0 to y1)."""
    dy = y1 - y0
    with np.errstate(all="ignore"):
        return np.where(np.abs(dy) > 1e-10, dx * (np.exp(y1) - np.exp(y0)) / dy, dx * np.exp(0.5 * (y0 + y1)))


def cpoly(p, e, v, occupied, renorm=True, iters=20, limiter="central"):
    """Corrected segmented log polygon (rev 2 final candidate).  Knots (m_b, c_b) with
    c_b = l_b - phi(s_b w_b) at the fixed point of the corrected central secants; log density linear
    between adjacent knots of an occupied segment, extended by the end secant in the segment's end
    half-bins; empty bins and one-bin segments read p_b/w_b; with renorm, each segment of 2+ bins is
    rescaled so its integral equals its total bin mass (segment-mass preserving)."""
    w = np.diff(e); m = 0.5 * (e[:-1] + e[1:]); B = w.size
    occ = np.asarray(occupied, bool)
    ell = _ell(p, e)
    sl = segment_slopes(p, e, occ, iters=iters, limiter=limiter)
    with np.errstate(all="ignore"):
        c = np.where(np.isfinite(ell), ell - phi(sl * w[None, :]), ell)
    n = p.shape[0]; rows = np.arange(n)
    idx = np.clip(np.digitize(v, e) - 1, 0, B - 1)
    inside = (v >= e[0]) & (v <= e[-1])
    logout = ell[rows, idx].copy()
    with np.errstate(all="ignore"):
        for b0, b1 in _segments(occ):
            L = b1 - b0
            if L < 2:
                continue
            cs = c[:, b0:b1]; ms = m[b0:b1]
            sec = np.diff(cs, axis=1) / np.diff(ms)[None, :]
            ylo = cs[:, 0] - sec[:, 0] * (ms[0] - e[b0])
            yhi = cs[:, -1] + sec[:, -1] * (e[b1] - ms[-1])
            if renorm:
                tot = _int_exp_lin(ylo, cs[:, 0], ms[0] - e[b0]) + _int_exp_lin(cs[:, -1], yhi, e[b1] - ms[-1])
                tot = tot + np.sum(_int_exp_lin(cs[:, :-1], cs[:, 1:], np.diff(ms)[None, :]), axis=1)
                mass = np.sum(p[:, b0:b1], axis=1)
                shift = np.log(mass) - np.log(tot)
            else:
                shift = np.zeros(n)
            sel = (idx >= b0) & (idx < b1)
            if not sel.any():
                continue
            r, x = rows[sel], v[sel]
            kn = np.concatenate([[e[b0]], ms, [e[b1]]])
            yk = np.column_stack([ylo, cs, yhi])[r]
            j = np.clip(np.searchsorted(kn, x, side="right") - 1, 0, kn.size - 2)
            t = (x - kn[j]) / (kn[j + 1] - kn[j])
            ii = np.arange(r.size)
            logout[sel] = yk[ii, j] + t * (yk[ii, j + 1] - yk[ii, j]) + shift[r]
        res = np.exp(logout)
    return np.where(inside, np.where(np.isfinite(res), res, 0.0), 0.0)
