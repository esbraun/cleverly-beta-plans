"""X151-F18 probe 1: does the scale cells' under-coverage grow with n at a fixed sparse count?

Development probe (exploratory, not a gate). Mix laws with 30% high clusters (hi 0.9) of 20 rows,
lo scaled so the low region expects about 36 treated rows at every n:
n = 2,000 (J 100, lo 0.026), 4,000 (J 200, lo 0.013), 8,000 (J 400, lo 0.0065, the scale law).
Unclustered fits, cross-fitted, D2's learners, as the scale_L0.0065_noid cell. Run from a
cleverly-tmle checkout:

    PYTHONPATH=src:. python p01_n_ladder.py <reps> <jobs> <out.json>
"""

import json
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace

import numpy as np

from tests.studies import sparse_arm_support as s

RUNGS = {"n2000": (100, 0.026), "n4000": (200, 0.013), "n8000": (400, 0.0065)}
BASE = s.BY_NAME["scale_L0.0065_noid"]
TRUTH = s.inputs()["truths"]["scale_L0.0065_noid"]


def one(task):
    rung, rep = task
    J, lo = RUNGS[rung]
    law = s._mix(int(0.3 * J), 0.9, lo, J=J, M=20)
    cell = replace(BASE, name=f"F18p1_{rung}", law=law)
    inputs = s.inputs()
    inputs["truths"].setdefault(cell.name, TRUTH)
    rows = s.one_rep(cell, rep)
    return rung, rep, {e: {k: rows[e][k] for k in ("psi", "truth", "lo", "hi", "lab", "sup", "c_lab", "raw_lo", "raw_hi")} for e in rows}


def main():
    reps, jobs, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    tasks = [(r, i) for r in RUNGS for i in range(reps)]
    res = {}
    with ProcessPoolExecutor(jobs) as ex:
        for rung, rep, rows in ex.map(one, tasks, chunksize=4):
            res.setdefault(rung, []).append(rows)
    json.dump(res, open(out, "w"))
    for rung, lst in res.items():
        for est in ("ate", "ey1"):
            z = {k: np.array([r[est][k] for r in lst]) for k in lst[0][est]}
            sup = (z["sup"] == 1) & (z["lab"] == 0)
            err = z["psi"] - z["truth"]
            cov = (z["lo"] <= z["truth"]) & (z["truth"] <= z["hi"])
            se = (z["hi"] - z["lo"]) / (2 * 1.96)
            print(rung, est, "supported", sup.sum(), "cov %.3f" % cov[sup].mean(),
                  "se/sd %.3f" % (se[sup].mean() / err[sup].std()),
                  "c_lab median %.1f" % np.median(z["c_lab"][sup]))


if __name__ == "__main__":
    main()
