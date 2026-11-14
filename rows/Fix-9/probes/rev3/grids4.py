"""Rev-3 grid with relative gap bins (grids3 plus a relative test on each gap).

As grids3, except that an empty run becomes a gap bin only if it is longer than gap_factor * h AND
longer than rel_factor times the span of the min(floor, rows in its core bin) observations next to
it on its inner side (rel_rows='floor', the default and the rev 3 rule, uses `floor` observations; rel_rows='need' uses min(floor, rows in the core bin)).
A shorter run is ordinary sampling spacing; isolating the rows beyond it would leave a bin with too
few rows for a learned hazard.

Rev-2 docstring:

Core: equal-mass edges of K bins.  h = (q(1-1/K) - q(1/K)) / (K - 2).  Every core bin wider than
width_factor * h is cut into equal pieces no wider than that.  Inside each core bin, a maximal run of
pieces holding no observation and spanning more than gap_factor * h becomes one empty bin (a gap
bin).  Each remaining maximal non-empty stretch is merged from its outer end (farther from the
sample median) inward, closing a bin once it holds at least min(floor, rows in the stretch) rows;
a short remainder at the stretch's inner end joins the last closed bin.  Core edges are kept.
"""
import numpy as np
from cleverly.learners.density import bin_edges


def _count(s, lo, hi):
    return int(np.searchsorted(s, hi, "right") - np.searchsorted(s, lo, "left"))


def _merge(s, cuts, upper, floor):
    """cuts: increasing edges of one non-empty stretch (first and last are kept)."""
    lo, hi = cuts[0], cuts[-1]
    need = min(floor, _count(s, lo, hi))
    inner = list(cuts[1:-1])
    seq = inner[::-1] if upper else inner
    kept, start = [], (hi if upper else lo)
    for cut in seq:
        cnt = _count(s, cut, start) if upper else _count(s, start, cut)
        if cnt >= need:
            kept.append(cut); start = cut
    if kept:
        end = lo if upper else hi
        rem = _count(s, end, kept[-1]) if upper else _count(s, kept[-1], end)
        if rem < need:
            kept.pop()
    return kept


def gap_edges(a, k, floor=20, width_factor=1.0, gap_factor=2.0, rel_factor=1.0, rel_rows="floor"):
    a = np.asarray(a, float)
    e = bin_edges(a, k)
    K = e.size - 1
    h = width_factor * (e[K - 1] - e[1]) / max(K - 2, 1)
    s = np.sort(a)
    med = np.median(a)
    out = [e[0]]
    for lo, hi in zip(e[:-1], e[1:]):
        parts = int(np.ceil((hi - lo) / h - 1e-9)) if h > 0 else 1
        if parts <= 1:
            out.append(hi); continue
        cuts = np.linspace(lo, hi, parts + 1)
        counts = np.array([_count(s, x, y) if j == parts - 1 else _count(s, x, y) - _count(s, y, y)
                           for j, (x, y) in enumerate(zip(cuts[:-1], cuts[1:]))])
        empty = counts == 0
        upper_bin = 0.5 * (lo + hi) > med
        rr = min(floor, int(counts.sum())) if rel_rows == "need" else floor
        rr = max(rr, 1)
        # segments: runs of empty pieces wider than gap_factor*h become gap bins
        edges_here = []
        j = 0
        stretch_start = 0
        segs = []   # (type, i0, i1) over piece indices [i0, i1)
        while j < parts:
            if empty[j]:
                j2 = j
                while j2 < parts and empty[j2]:
                    j2 += 1
                x0, x1 = cuts[j], cuts[j2]
                if upper_bin:
                    i = int(np.searchsorted(s, x0, "right"))
                    inner = x0 - s[max(i - rr, 0)]
                else:
                    i = int(np.searchsorted(s, x1, "left"))
                    inner = s[min(i + rr - 1, s.size - 1)] - x1
                if (x1 - x0) > gap_factor * h and (x1 - x0) > rel_factor * inner:
                    if j > stretch_start:
                        segs.append(("data", stretch_start, j))
                    segs.append(("gap", j, j2))
                    stretch_start = j2
                j = j2
            else:
                j += 1
        if parts > stretch_start:
            segs.append(("data", stretch_start, parts))
        upper = 0.5 * (lo + hi) > med
        for typ, i0, i1 in segs:
            if typ == "gap":
                edges_here += [cuts[i0], cuts[i1]]
            else:
                sub = cuts[i0:i1 + 1]
                edges_here += [sub[0], sub[-1]] + _merge(s, sub, upper, floor)
        out.extend(edges_here)
        out.append(hi)
    return np.unique(np.asarray(out, float))
