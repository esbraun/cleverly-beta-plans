"""T6, T7: the band is sup-t over the grid points below 1 and labelled simultaneous; intervals
pointwise. Recompute the critical value's role: band half-width = critical_value * std_error,
pointwise half-width = z_{1-alpha/2} * std_error; band >= pointwise; at alpha = 0.05 and 9
correlated points the critical value lies between z_{0.975} and the Bonferroni z_{1-0.05/18}.
Also the band's empirical simultaneous coverage over R replications (k = 3, stated before).
"""

import sys
import warnings

import numpy as np
from scipy import stats

from _tc import curve, effect_of, tc_frame

warnings.simplefilter("ignore")
f = tc_frame(2000, seed=5)
c = curve(effect_of(f), "S", ("W1",))
z = stats.norm.isf(0.025)
rows = [r for r in c.rows("toc") if r["q"] < 1]
half = np.array([(r["upper"] - r["lower"]) / 2 for r in rows])
bhalf = np.array([(r["band_upper"] - r["band_lower"]) / 2 for r in rows])
se = np.array([r["std_error"] for r in rows])
est = np.array([r["estimate"] for r in rows])
print("pointwise half / se:", np.round(half / se, 6)[:3], "z:", round(z, 6))
print("band half / se:", np.round(bhalf / se, 6)[:3], "critical_value:", c.critical_value)
print("band centred on estimate:", bool(np.allclose([(r["band_upper"] + r["band_lower"]) / 2 for r in rows], est)))
print("pointwise centred on estimate:", bool(np.allclose([(r["upper"] + r["lower"]) / 2 for r in rows], est)))
print("z < c < Bonferroni:", z < c.critical_value < stats.norm.isf(0.05 / 18), stats.norm.isf(0.05 / 18))
print("gain rows have no band:", all(r["band_lower"] is None or not np.isfinite(r["band_lower"]) for r in c.rows("gain")))
txt = str(c.summary(detail="full"))
for word in ("simultaneous", "pointwise", "band", "sup"):
    print(f"summary mentions {word!r}:", word in txt.lower())
R = int(sys.argv[1]) if len(sys.argv) > 1 else 40
hits = []; phits = []
for rep in range(R):
    cc = curve(effect_of(tc_frame(2000, seed=500 + rep)), "S", ("W1",), random_state=rep, n_half_samples=500)
    rr = [r for r in cc.rows("toc") if r["q"] < 1]
    truth = np.array([1 - r["q"] for r in rr])
    hits.append(all(r["band_lower"] <= t <= r["band_upper"] for r, t in zip(rr, truth)))
    phits.append(all(r["lower"] <= t <= r["upper"] for r, t in zip(rr, truth)))
print(f"R={R}: band simultaneous coverage {np.mean(hits):.3f}; all-pointwise joint coverage {np.mean(phits):.3f}; "
      f"k=3 limit for 0.95: +-{3*np.sqrt(0.0475/R):.3f}")
