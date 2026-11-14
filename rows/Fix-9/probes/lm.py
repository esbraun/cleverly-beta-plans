"""Mass-preserving, minmod-limited piecewise LINEAR reconstruction (MUSCL in density space).

f(a) = p_b / w_b + s_b (a - m_b) on bin b; exact mass, exact value p_b/w_b at the bin centre.
Interior slopes: minmod of the two centre-to-centre secants (keeps edge values between the
neighbours' averages, hence nonnegative).  Outer bins: minmod of the last two secants, then
|s| <= 2 f_b / w_b so the outer edge value stays >= 0.
"""
import numpy as np
from mm import minmod


def lm_slopes(p, edges):
    w = np.diff(edges)
    m = 0.5 * (edges[:-1] + edges[1:])
    f = p / w[None, :]
    sec = np.diff(f, axis=1) / np.diff(m)[None, :]
    s = np.zeros_like(f)
    s[:, 1:-1] = minmod(sec[:, :-1], sec[:, 1:])
    if w.size >= 3:
        s[:, 0] = minmod(sec[:, 0], sec[:, 1])
        s[:, -1] = minmod(sec[:, -1], sec[:, -2])
    import os
    cap = float(os.environ.get("LMCAP", "1.0")) * f / w[None, :]
    return np.clip(s, -cap, cap)


def lm_density(p, edges, v):
    s = lm_slopes(p, edges)
    w = np.diff(edges)
    m = 0.5 * (edges[:-1] + edges[1:])
    idx = np.clip(np.digitize(v, edges) - 1, 0, w.size - 1)
    rows = np.arange(p.shape[0])
    inside = (v >= edges[0]) & (v <= edges[-1])
    val = p[rows, idx] / w[idx] + s[rows, idx] * (v - m[idx])
    return np.where(inside, np.maximum(val, 0.0), 0.0)
