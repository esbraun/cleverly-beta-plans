import sys, pickle, warnings, time, gc
warnings.simplefilter("ignore")
import numpy as np
R = "/tmp/claude-0/-home-user/5b2ac308-9873-57f8-a3ad-b2d9ab73ba19/scratchpad/rev2/"
res = pickle.load(open(R + "res20000.pkl", "rb")); rows = pickle.load(open(R + "rows20000.pkl", "rb"))
from cleverly.sensitivity import balance_time as bt
from cleverly.sensitivity import _balance_time_bands as tb
from cleverly.sensitivity._balance_bands import layout, null_form
from nf5 import null_form5
data = res.data
exps, _ = bt.longitudinal_exposures(data, res.mechanism, tuple(res.config.g_bounds), feedback=True)
base = np.asarray(data.weights, float)
sources, every, cand = tb._sources(exps, rows, base, None, {})
T = int(sys.argv[1]); chunk = 256; elements = int(sys.argv[2])
specs = [(l.lay.score, l.lay.clipped, l.lay.base, l.lay.matrix, l.lay.contrasts, l.treatment) for l, _ in every]
del sources, every; gc.collect()
told = tnew = 0.0; bad = 0; w1 = 0
for s, c, b, m, con, t in specs:
    lay = layout(np.tile(s, (T, 1)), np.tile(c, (T, 1)), np.tile(b, T), np.tile(m, (T, 1)), con); tr = np.tile(t, T)
    if any((bl.stop - bl.start) == 1 for bl in __import__("cleverly.sensitivity._balance_bands", fromlist=["_blocks"])._blocks(m.shape[1], lay.n)):
        w1 += 1
    t0 = time.time()
    try:
        new = null_form5(lay, tr, elements=elements)
    except NotImplementedError:
        new = null_form(lay, tr)
    tnew += time.time() - t0
    if T == 1:
        t0 = time.time(); old = null_form(lay, tr); told += time.time() - t0
        if not (np.array_equal(old.se, new.se, equal_nan=True) and np.array_equal(old.centre, new.centre, equal_nan=True)): bad += 1
    del lay
print("T", T, "elements", elements, "old", round(told, 2), "new", round(tnew, 2), "mismatched layers", bad, "width1 layers", w1)
