"""Finding 5: size of the joint test with unequal weights, from whole fits with no effect modification.

usage: f5.py layout draws ; prints rejections at .05 and .01
"""
import sys
from cleverly.exceptions import CapabilityError
import numpy as np
from common import *  # noqa
from cleverly.bases import Linear, Modifiers
layout, draws, first = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
G, PERU = 40, 12
p, ref = [], []
for seed in range(first, first + draws):
    rng = np.random.default_rng(10_000 + seed)
    psu = np.repeat(np.arange(G), PERU); n = psu.size
    w, x = rng.normal(size=n), rng.normal(size=n)
    thin = np.isin(psu, THIN) if "thin" in layout else np.isin(psu, np.arange(0, G, 2))
    a = rng.permutation(np.arange(n) % 2).astype(float)
    wt = np.ones(n)
    if "unit" in layout: wt = np.exp(rng.normal(size=G) * 0.6)[psu]
    if "row" in layout: wt = np.exp(rng.normal(size=n) * 0.6)
    if "level" in layout: wt = np.where(thin & (psu % 2 == 0), 6.0, 1.0) * np.exp(0.5 * rng.normal(size=G))[psu]
    wt = wt / wt.mean()
    y = 0.4 * w + 0.5 * a + rng.normal(size=n) + 0.3 * rng.normal(size=G)[psu]
    fr = pd.DataFrame({"Y": y, "A": a, "V": thin * 1.0, "X": x, "W": w, "psu": psu, "st": psu // 2, "wt": wt})
    fr, rep = design(fr, "JKn" if "JKn" in layout else "JK1")
    try:
        t = point(fr, rep).heterogeneity_test()
        p.append(t.p_value); ref.append(t.reference)
    except CapabilityError:
        p.append(np.nan); ref.append("withheld")
np.save(sys.argv[4], np.array(p))
