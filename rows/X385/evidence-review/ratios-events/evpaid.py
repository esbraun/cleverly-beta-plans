"""Hazard event curves: which constant levels are paid by a zero-event cell of X353 at the horizon?

Use: evpaid.py fresh CELL LO HI    fresh draws of the plan's screen, all visits
     evpaid.py study CELL LO HI    registered draws of thin-node-supplement
One line a draw and visit: hits, hits that are paid, whether the ordinary interval is there, covers.
"""

import sys, collections, warnings

warnings.filterwarnings("ignore")
import os

sys.path.insert(0, os.environ["RATIOS"])
from multiprocessing import Pool
import re, numpy as np
from events import D, names


def match(f, fit, h):
    """Hits, and how many have every scored row in a zero-event cell at the horizon."""
    held = np.zeros(len(f), bool)
    for b in D.sequential_module.boundary_cells(fit):
        if b.time == h and b.order is not None and b.mass is not None:
            held |= np.asarray(b.rows) & (
                D.sequential_module.boundary_coefficient(fit, h) != 0
            )
    n = 0
    for x in fit._level_hits:
        t, level, value, units = re.search(
            r"visit (\d+), level ([\d.]+), value ([\d.]+) \((\d+) units", x
        ).groups()
        n += float(value) == 0 and int(
            (held & (f[f"A{t}"] == float(level))).sum()
        ) == int(units)
    return len(fit._level_hits), n


def one(a):
    kind, c, j = a
    cell = D.CELLS[c]
    seed = (
        [27010121, names.index(c), j]
        if kind == "fresh"
        else D.seed_of("x353-run", c, j)
    )
    f = D.draw(cell, np.random.default_rng(seed))
    try:
        r = D.fit(cell, f)
    except Exception as e:
        return [(j, h, type(e).__name__, 0, 0, 0) for h in D.HORIZONS]
    out = []
    for h in D.HORIZONS:
        e = r.estimates[D.level_name(h)]
        p = e._before_level or e
        fit = r.fits[f"stay @ t={h}"]
        k, m = match(f, fit, h)
        ok = p.supplies_inference
        out.append(
            (j, h, k, m, int(ok), int(ok and p.ci[0] <= D.truth(cell, h) <= p.ci[1]))
        )
    return out


if __name__ == "__main__":
    kind, c, lo, hi = sys.argv[1:]
    with Pool(4) as q:
        rows = [
            x
            for o in q.imap(
                one, [(kind, c, j) for j in range(int(lo), int(hi))], chunksize=4
            )
            for x in o
        ]
    with open(f"{os.environ['OUT']}/{kind}-{c}-{lo}.csv", "w") as g:
        for x in rows:
            print(*x, sep=",", file=g)
    for h in D.HORIZONS:
        t = collections.defaultdict(lambda: [0, 0])
        for j, hh, k, m, ok, cov in rows:
            if hh != h:
                continue
            g = (
                "failed"
                if isinstance(k, str)
                else "no interval before"
                if not ok
                else "no hit"
                if not k
                else "all hits paid"
                if k == m
                else "some hit not paid"
            )
            t[g][0] += 1
            t[g][1] += cov
        print(
            kind,
            c,
            "visit",
            h,
            {k: (v[1], v[0], round(v[1] / v[0], 3)) for k, v in sorted(t.items())},
            flush=True,
        )
