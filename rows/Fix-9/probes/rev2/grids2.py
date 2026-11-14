"""Rev-2 grid: equal-mass core of K bins, robust width cap, per-parent count floor.

h = (q(1 - 1/K) - q(1/K)) / (K - 2): the mean width of the K - 2 interior core bins, so one extreme
dose cannot coarsen the grid.  A core bin wider than width_factor * h is split into equal pieces no
wider than that.  Within each core bin holding m rows, pieces are merged from the parent's outer end
(the end farther from the sample median) inward, closing a piece once it holds at least
min(floor, m) rows; a short remainder at the inner end joins the last closed piece.  Core edges are
never removed.
"""
import numpy as np
from cleverly.learners.density import bin_edges


def robust_edges(a, k, floor=20, width_factor=1.0):
    a = np.asarray(a, float)
    e = bin_edges(a, k)
    K = e.size - 1
    h = width_factor * (e[K - 1] - e[1]) / max(K - 2, 1)
    s = np.sort(a)
    med = np.median(a)
    out = [e[0]]
    for lo, hi in zip(e[:-1], e[1:]):
        w = hi - lo
        parts = int(np.ceil(w / h - 1e-9)) if h > 0 else 1
        if parts <= 1:
            out.append(hi)
            continue
        cuts = np.linspace(lo, hi, parts + 1)
        m = np.searchsorted(s, hi, "right") - np.searchsorted(s, lo, "left")
        need = min(floor, m)
        upper = 0.5 * (lo + hi) > med          # parent above the median: walk from its top
        inner = cuts[1:-1]
        seq = inner[::-1] if upper else inner
        kept, start = [], (hi if upper else lo)
        for cut in seq:
            cnt = (np.searchsorted(s, start, "right") - np.searchsorted(s, cut, "left")) if upper else \
                  (np.searchsorted(s, cut, "right") - np.searchsorted(s, start, "left"))
            if cnt >= need:
                kept.append(cut)
                start = cut
        # remainder between the last kept cut and the parent's inner end
        if kept:
            inner_end = lo if upper else hi
            rem = (np.searchsorted(s, kept[-1], "right") - np.searchsorted(s, inner_end, "left")) if upper else \
                  (np.searchsorted(s, inner_end, "right") - np.searchsorted(s, kept[-1], "left"))
            if rem < need:
                kept.pop()
        out.extend(sorted(kept))
        out.append(hi)
    return np.unique(np.asarray(out, float))
