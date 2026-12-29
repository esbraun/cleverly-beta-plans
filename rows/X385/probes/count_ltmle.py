"""The rule of section 2.2a on the flagged draws of a longitudinal-repeated-outcome property stream.

usage: count_ltmle.py FAMILY CONFIG   (cwd: a cleverly-tmle checkout on PYTHONPATH)
Prints, per estimate, how many draws are withheld, labelled or only widened, and the widest ratio
of the new standard error to the old one.
"""

import collections
import sys
import time
import warnings

import cleverly.longitudinal.estimator as E
import level_rule as L
import numpy as np
from tests.studies import ltmle_repeated_properties as m

warnings.filterwarnings("ignore")
old = E._judge_unseen_means
seen = collections.defaultdict(list)


def judge(data, estimates, contributors, support_of, scaler):
    done = old(data, estimates, contributors, support_of, scaler)
    for name, row in L.decide(data, done, contributors, scaler, True).items():
        seen[name].append((*row, draw))
    return done


E._judge_unseen_means = judge
spec = next(x for x in m.FIT_SETS if x[:2] == tuple(sys.argv[1:3]))
flagged = total = 0
for (p,) in m._payloads((spec,)):
    total += 1
    draw = p[2]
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
    if hit:
        flagged += 1
        m._fit_drawn(p, f)
print("==", *spec[:2], "draws", total, "flagged", flagged, "CPU", round(time.process_time()))
for name, rows in sorted(seen.items()):
    count = collections.Counter(r[0] for r in rows)
    print("  ", name, dict(count), "max s1", round(max(r[1] for r in rows), 3), "max s2",
          round(max(r[2] for r in rows), 3), "widest", round(max(r[3] for r in rows), 3))
