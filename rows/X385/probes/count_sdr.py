"""Refit the flagged draws of the two repeated-outcome studies' property streams; print shares.

usage: count_sdr.py sdr|ltmle FAMILY CONFIG   (cwd: a cleverly-tmle checkout on PYTHONPATH)
"""

import sys
import time
import warnings

import numpy as np

warnings.filterwarnings("ignore")
import level_rule as L
from tests.studies import ltmle_repeated_properties as l
from tests.studies import sdr_repeated_properties as s

m = {"sdr": s, "ltmle": l}[sys.argv[1]]
spec = next(x for x in m.FIT_SETS if x[:2] == tuple(sys.argv[2:4]))
L.install()
worst = {}
draws = {}
for (p,) in m._payloads((spec,)):
    f = m._draw(p)
    x = {c: f[c].to_numpy() for c in f}
    hit = False
    for rev in range(1 + (spec[0] == "rule_necessity")):
        keep = x["A1"] == 1
        for t in (2, 3):
            a, y = x[f"A{t}"], x[f"Y{t}"]
            keep = keep & (a == ((x[f"Y{t - 1}"] > 0) ^ bool(rev))) & np.isfinite(y)
            hit |= any(
                (keep & (a == j)).any() and np.ptp(y[keep & (a == j)]) < 1e-14 for j in (0, 1)
            )
    if not hit:
        continue
    L.LOG.clear()
    m._fit_drawn(p, f)
    for rec in L.LOG:
        for name, (share, v, own, info) in rec["rev6"].items():
            worst.setdefault(name, []).append((round(share, 4), p[2], info))
            draws.setdefault(p[2], []).append(share)
top = [max(v) for v in draws.values()]
print(m.STUDY.slug, spec, "flagged draws", len(draws), "over .10", sum(t > 0.1 for t in top),
      ".01 to .10", sum(0.01 < t <= 0.1 for t in top), "CPU", round(time.process_time()))
for name, v in sorted(worst.items()):
    print("  ", name, len(v), "max", max(v)[0], "median", round(float(np.median([q[0] for q in v])), 4), max(v)[1:])
