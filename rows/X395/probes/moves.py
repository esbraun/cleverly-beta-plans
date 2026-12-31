"""Reread the Riesz switches with their actual arm names and judge inputs."""

import sys
import numpy as np
from tests.studies import riesz_point_properties as p
from cleverly.inference.delta import cornish_fisher_factor
from inventory2 import rows

keys = {tuple(map(int, a.split("/"))) for a in sys.argv[1:]}
ids = {i for n, i in keys}
committed = {(r["replicate"], r["cell"]): r for r in rows(p.STUDY, True) if r["replicate"] in ids}
truth = p.TRUTHS["rr"]
for k in p._payloads(p.STUDY, p.REPLICATES):
    _, label, r, n, _, _, seed = k[0]
    if (n, r) not in keys or p._group(label) != "ladder":
        continue
    frame = p._draw(k)
    for arm in sorted({a for _, _, _, a, e in p._cells("ladder", n) if e == "rr"}):
        e = p.tools.fit_arm(p.study.ARMS[arm], frame, seed).estimates["rr"]
        if not e.supplies_inference or 2 * abs(e.acceleration) <= e.plugin_std_error:
            continue
        assert e.reference_df is None and not e.curve_t_reference and e.replicate is None
        cell = p.study.cell(arm, "rr", n)
        row = committed[r, cell]
        lo, hi = e.plugin_interval
        shift = e.acceleration * cornish_fisher_factor(0.05) * e.plugin_std_error
        l, h = lo * np.exp(min(0, shift)), hi * np.exp(max(0, shift))
        flags = lambda a, b: (int(a <= truth <= b), int(a > 1 or b < 1))
        print(
            r,
            cell,
            e.support.label,
            row["role"],
            round(e.psi, 8),
            round(np.exp(row["estimate"]), 8),
            np.round([truth, lo, hi, l, h], 8),
            int(row["covered"]),
            int(row["rejected"]),
            flags(lo, hi),
            flags(l, h),
            flush=True,
        )
