"""Mass-preserving, minmod-limited piecewise log-linear reconstruction of bin densities."""
import numpy as np


def minmod(x, y):
    return np.where(np.sign(x) == np.sign(y), np.sign(x) * np.minimum(np.abs(x), np.abs(y)), 0.0)


def slopes(p, edges):
    with np.errstate(all="ignore"):
        return _slopes(p, edges)


def _slopes(p, edges):
    w = np.diff(edges)
    m = 0.5 * (edges[:-1] + edges[1:])
    ell = np.log(np.clip(p, 1e-300, None) / w[None, :])
    sec = np.diff(ell, axis=1) / np.diff(m)[None, :]          # (n, B-1)
    B = w.size
    s = np.zeros_like(ell)
    s[:, 1:-1] = minmod(sec[:, :-1], sec[:, 1:])
    if B >= 3:
        s[:, 0] = minmod(sec[:, 0], sec[:, 1])
        s[:, -1] = minmod(sec[:, -1], sec[:, -2])
    return s


def _log_shape(s, x, w):
    """log of s exp(s x)/expm1(s w) for x in [0, w]; -log w at s = 0."""
    small = np.abs(s * w) < 1e-8
    ss = np.where(small, 1.0, s)
    big = ss * w > 30
    # log|expm1(s w)|
    lex = np.where(big, ss * w + np.log(-np.expm1(-np.minimum(ss * w, 700))),
                   np.log(np.abs(np.expm1(np.where(big, 0.0, ss * w))) + 1e-300))
    val = np.log(np.abs(ss)) + ss * x - lex
    return np.where(small, -np.log(w) + s * (x - w / 2), val)


def mm_density(p, edges, v, s=None):
    with np.errstate(all="ignore"):
        return _mm_density(p, edges, v, s)


def _mm_density(p, edges, v, s=None):
    if s is None:
        s = slopes(p, edges)
    w = np.diff(edges)
    idx = np.clip(np.digitize(v, edges) - 1, 0, w.size - 1)
    rows = np.arange(p.shape[0])
    inside = (v >= edges[0]) & (v <= edges[-1])
    sb = s[rows, idx]
    x = v - edges[idx]
    logf = np.log(np.clip(p[rows, idx], 1e-300, None)) + _log_shape(sb, x, w[idx])
    return np.where(inside, np.exp(logf), 0.0)
