"""Findings 1, 3 and 4 on contrived records, with the study's own gates and pilot rules."""
import sys; sys.path[:0] = ["src", "."]
import numpy as np, pandas as pd
from tests.studies import cumulative_bound_omission as s, cumulative_bound_omission_pilot as p
def rec(cell, n, shown, added, hits, ref, ratio=None, reach=None, clipped=.01, late=True):
    j = np.arange(n)
    b = pd.DataFrame(dict(cell=cell, arm="bounded", replicate=j, ratio=np.where((j < added) | (j >= shown), .8, 1.),
        reach=np.where(j < shown, .4, .8), withheld=(j >= shown).astype(int), level_ratio=1.,
        covered=((j >= shown - hits) if late else (j < hits)).astype(int), clipped=clipped, psi=0., se=1., truth=0., zero=0, seconds=0.))
    if ratio is not None: b["ratio"] = ratio
    if reach is not None: b["reach"] = reach
    return pd.concat([b, b.assign(arm="open", covered=(j < ref).astype(int))])
for name, a in {"1: b1": ("b1", 30000, 11100, 9990, 10092, 28920), "4: k4": ("k4", 4000, 4000, 0, 3760, 3760, None, None, .01, False),
                "3: p1": ("p1", 6000, 0, 0, 2850, 5760, .8, .01, .01, False)}.items():
    r = rec(*a); print("==", name, p.decisions(r).decision.tolist()); print(s.gate_table(r)[["gate","draws","verdict","reading"]].to_string(index=False))
