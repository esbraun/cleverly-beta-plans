"""Diagnosis of the wrong_arm control at RUN c3eaa04e (not a gate).

Splits the mutation-supported EY1 fits of L0.02_id and L0.02_noid into those the shipped rule
also supports and those the mutation newly supports, and reads the mutated, shipped and raw
intervals on each. Run from a cleverly-tmle worktree at the RUN:

    PYTHONPATH=src:. python <this file> <plans>/rows/X151/fixes/F5/registered/result/units/c3eaa04e3ad9
"""

import sys
from pathlib import Path

import numpy as np

from tests.studies import sparse_arm_support as s

root = Path(sys.argv[1])
for name in ("L0.02_id", "L0.02_noid"):
    cell = s.BY_NAME[name]
    zs = [np.load(f, allow_pickle=False) for f in sorted((root / name).glob("*.npz"))]
    raw = {k: np.concatenate([z[k] for z in zs]) for k in zs[0].files if k != "meta"}
    z = s.arrays(cell, raw, "ey1")
    sup, mut = s.supported(z), s.supported(z, "wrong_arm_")
    print(name, "shipped supported", round(sup.mean(), 4), "mutation supported", round(mut.mean(), 4))
    for label, mask in (("all", mut), ("newly", mut & ~sup), ("also shipped", mut & sup)):
        print("  mutated interval,", label, s.coverage(mask, s.covers(z, "wrong_arm_")))
    print("  shipped interval, newly", s.coverage(mut & ~sup, s.covers(z)))
    print("  raw interval, newly", s.coverage(mut & ~sup, s.covers(z, "raw_")))
    print("  median c_lab, newly", float(np.nanmedian(z["c_lab"][mut & ~sup])))
