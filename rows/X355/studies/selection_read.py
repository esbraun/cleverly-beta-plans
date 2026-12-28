"""    python selection_read.py LATE LATE ... -- FILE.npy ...    (the output of selection.py)"""
import sys
import numpy as np

cut = sys.argv.index("--")
late = [float(x) for x in sys.argv[1:cut]]
o = np.vstack([np.load(p) for p in sys.argv[cut + 1:]])
SD = np.sqrt(.5925)  # of the outcome of the followers, at the empty history's place
for j, (name, w) in enumerate([(f"mean {q}", .5 * q) for q in late] + [("difference", .0185)]):
    psi, se, _, shown = o[:, 4 * j:4 * j + 4].T
    shown = shown > 0
    for k in (0, .3, 1):
        hit = abs(psi + k * w * SD) <= 1.96 * se
        print(name, "error", k, "shown", shown.sum(), "of", len(shown),
              *[round(float(np.mean(hit[g])), 3) if g.any() else None for g in (shown, ~shown, shown | True)])
