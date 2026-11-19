"""Rev 3.5 witness W4f design: 20,000 Gaussian quantiles with the largest moved out so that the
top empty run is r times the span of the 20 rows below it.  Rows in the last bin, shipped grid
(factor 1) against the candidate (factor 3 for a stretch thinner than TAIL_ROWS)."""
import numpy as np
from scipy import stats
import m2patch
import cleverly.learners.density as dm
shipped = dm._refine; m2patch.THIN = 3.0
n = 20000
base = stats.norm.ppf((np.arange(1, n + 1) - 0.5) / n)
local = base[-2] - base[-22]
for r in (0.5, 1.5, 2.5, 3.5, 5.0):
    a = base.copy(); a[-1] = a[-2] + r * local
    out = {}
    for v, f in (("shipped", shipped), ("thin3", m2patch._refine)):
        dm._refine = f
        try:
            e = dm.bin_edges(a, dm.default_density_bins(n))
        finally:
            dm._refine = shipped
        c = np.histogram(a, e)[0]
        out[v] = (int(c[-1]), int(c[-2]) if c.size > 1 else None)
    print("r=%.1f local=%.3f max=%.3f last-bin rows / next: shipped %s thin3 %s" % (r, local, a[-1], out["shipped"], out["thin3"]))
print("mirrored (the smallest dose moved down):")
for r in (0.5, 1.5, 2.5, 3.5, 5.0):
    a = base.copy(); a[-1] = a[-2] + r * local; a = -a
    out = {}
    for v, f in (("shipped", shipped), ("thin3", m2patch._refine)):
        dm._refine = f
        try:
            e = dm.bin_edges(a, dm.default_density_bins(n))
        finally:
            dm._refine = shipped
        c = np.histogram(a, e)[0]
        out[v] = (int(c[0]), int(c[1]))
    print("r=%.1f first-bin rows / next: shipped %s thin3 %s" % (r, out["shipped"], out["thin3"]))
