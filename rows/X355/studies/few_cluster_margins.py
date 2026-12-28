"""Which passing cells of the few-cluster studies could turn, from the draws of few_cluster_keys.py.

    python few_cluster_margins.py KEYS.csv [KEYS.csv ...]

The worst case of a cell withholds every draw with an empty history and counts each as a covered
draw lost. The coverage bound that the study recorded at the deciding look is lowered by 1.5 per draw.
"""
import sys, pandas as pd
from tests.studies.few_cluster_sequential import COVERAGE_FLOOR
from few_cluster_keys import cells

rows = [line.rstrip("\n").split(",") for path in sys.argv[1:] for line in open(path)]
keys = {(s, d, z, int(j)): [int(r) for r in e.split()] for s, d, z, j, _, e in rows}
print("keys", len(keys), "draws with an empty history", sum(map(len, keys.values())))
for study in sorted({k[0] for k in keys}):
    q = cells(study); hit, turn = 0, []
    for c in q.itertuples():
        e = keys.get((study, c.design, c.sizes, c.J))
        if e is None: continue
        n = int(c.decision_look); x = sum(r < n for r in e)
        if not x: continue
        # One lost draw of n lowers the bound by a little over 1 / n; 1.5 / n is on the safe side.
        hit += 1; low = c.coverage_bound - 1.5 * x / n
        if low < COVERAGE_FLOOR: turn.append((c.cell, n, x, round(c.coverage_bound, 5), round(low, 5)))
    print(study, "cells with such a draw", hit, "could turn", len(turn), "keys", len({t[0].split('-', 1)[1].split('-')[0] + t[0].split('__', 1)[1] for t in turn}))
    for t in turn: print("  ", *t)
