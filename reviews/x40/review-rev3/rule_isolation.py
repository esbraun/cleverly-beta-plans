"""Which R-b4 rules fire on the T-b8 grid witnesses (rule B: distinct values < 320 bins)."""
import numpy as np
import sys; sys.path.insert(0, "/home/claude/cleverly-beta-plans/reviews/x40/rev3")
from atom_check import flags, cont
rng = np.random.default_rng(4007)
for g in (0.05, 0.02, 0.015):
    for n in (1_000, 2_000):
        out = []
        for _ in range(200):
            a = np.round(cont(n, rng) / g) * g
            fa, fc = flags(a)
            out.append((fa > 0, fc > 0, len(np.unique(a)) < 320))
        o = np.mean(out, axis=0)
        print(f"grid {g} n={n}: (A) {o[0]:.3f}  (C) {o[1]:.3f}  (B, k<320) {o[2]:.3f}")
