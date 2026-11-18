"""M2 candidate grid rule, patched over cleverly.learners.density._refine when M2_THIN is set.

A run of empty pieces whose outer side holds fewer than TAIL_ROWS observations (it would close
an end stretch thinner than the floor) becomes a gap bin only when it is longer than M2_THIN
times the span of the TAIL_ROWS observations on its inner side; other runs keep factor 1."""
import itertools, math, os
import numpy as np
import cleverly.learners.density as dm

THIN = float(os.environ.get("M2_THIN", "0") or 0)


def _refine(a, core):
    k = core.size - 1
    if k < 3:
        return core
    h = dm._width_cap(core)
    if not h > 0.0:
        return core
    ordered = np.sort(a)
    median = float(np.median(a))
    out = [float(core[0])]
    for lower, higher in itertools.pairwise(core):
        parts = math.ceil((higher - lower) / h - 1e-9)
        if parts <= 1:
            out.append(float(higher))
            continue
        cuts = np.linspace(lower, higher, parts + 1)
        counts = np.array([dm._count(ordered, x, y) - (0 if j == parts - 1 else dm._count(ordered, y, y))
                           for j, (x, y) in enumerate(itertools.pairwise(cuts))])
        upper = 0.5 * (lower + higher) > median
        stretches = []
        start = 0
        j = 0
        while j < parts:
            if counts[j] > 0:
                j += 1
                continue
            stop = j
            while stop < parts and counts[stop] == 0:
                stop += 1
            x0, x1 = float(cuts[j]), float(cuts[stop])
            if upper:
                below = int(np.searchsorted(ordered, x0, side="right"))
                local = x0 - float(ordered[max(below - dm.TAIL_ROWS, 0)])
                beyond = int(ordered.size - np.searchsorted(ordered, x1, side="left"))
            else:
                above = int(np.searchsorted(ordered, x1, side="left"))
                local = float(ordered[min(above + dm.TAIL_ROWS - 1, ordered.size - 1)]) - x1
                beyond = int(np.searchsorted(ordered, x0, side="right"))
            factor = THIN if beyond < dm.TAIL_ROWS else 1.0
            if x1 - x0 > 2.0 * h and x1 - x0 > factor * local:
                if j > start:
                    stretches.append(("data", start, j))
                stretches.append(("gap", j, stop))
                start = stop
            j = stop
        if parts > start:
            stretches.append(("data", start, parts))
        for kind, first, last in stretches:
            piece = cuts[first: last + 1]
            out.extend([float(piece[0]), float(piece[-1])])
            if kind == "data":
                out.extend(dm._merge_stretch(ordered, piece, upper))
        out.append(float(higher))
    return np.asarray(np.unique(np.asarray(out, dtype=float)), dtype=float)


if THIN > 0:
    dm._refine = _refine
