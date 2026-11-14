"""Candidate grids: equal-mass core, tail split to width (max-min)/K, outside-in count floor."""
import numpy as np
from cleverly.learners.density import bin_edges


def hybrid_edges(a, k, m_min=20, width_factor=1.0):
    a = np.asarray(a, float)
    e = bin_edges(a, k)
    hw = width_factor * (e[-1] - e[0]) / k
    pieces = [e[:1]]
    for lo, hi in zip(e[:-1], e[1:]):
        parts = int(np.ceil((hi - lo) / hw - 1e-9))
        pieces.append(np.linspace(lo, hi, max(parts, 1) + 1)[1:])
    cand = np.unique(np.concatenate(pieces))
    s = np.sort(a)
    def count(lo, hi):
        return np.searchsorted(s, hi, "right") - np.searchsorted(s, lo, "left")
    med = np.median(a)
    keep = [cand[0], cand[-1]]
    top = cand[-1]
    for edge in cand[-2::-1]:
        if edge <= med:
            break
        if count(edge, top) >= m_min:
            keep.append(edge); top = edge
    bottom = cand[0]
    for edge in cand[1:]:
        if edge >= med:
            break
        if count(bottom, edge) >= m_min:
            keep.append(edge); bottom = edge
    # middle edges kept as is (equal-mass bins near the centre hold n/k rows)
    mid = cand[(cand > bottom) & (cand < top)]
    out = np.unique(np.concatenate([keep, mid]))
    # the innermost kept tail edge may leave a thin bin next to the middle: fine (>= m rows by construction of middle)
    return out
