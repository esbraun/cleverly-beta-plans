import sys, pickle, warnings, time, gc, dataclasses
warnings.simplefilter("ignore")
import numpy as np
R = "/tmp/claude-0/-home-user/5b2ac308-9873-57f8-a3ad-b2d9ab73ba19/scratchpad/rev2/"
res = pickle.load(open(R + "res20000.pkl", "rb"))
from cleverly.sensitivity import balance_time as bt
from cells3 import cells3
data = res.data
exps, _ = bt.longitudinal_exposures(data, res.mechanism, tuple(res.config.g_bounds), feedback=True)
base = np.asarray(data.weights, float)
T = int(sys.argv[1])
if T == 1:
    old = []
    for e in exps: old.extend(bt._cells(e, base)[0])
    t = time.time(); new = []
    for e in exps: new.extend(cells3(e, base))
    print("20k new", round(time.time() - t, 2), len(old), len(new))
    bad = 0
    for r, q in zip(old, new):
        a = (r.mean_group, r.mean_rest, r.mean_group_weighted, r.mean_rest_weighted, r.n_units, r.person_time_unweighted, r.person_time_weighted)
        b = (q[0][0], q[1][0], q[2][0], q[3][0], q[4], q[5], q[6])
        vs = [q[0][1], q[1][1]]
        sv = float(np.mean(vs)) if all(np.isfinite(vs)) else float("nan")
        sp = float(np.sqrt(sv)) if np.isfinite(sv) and sv > 0 else float("nan")
        if a != b or not (sp == r.spread or (np.isnan(sp) and np.isnan(r.spread))): bad += 1
    print("mismatched", bad)
else:
    bigbase = np.tile(base, T); tt = 0.0
    for e in exps:
        f = dataclasses.replace(e, rows=np.tile(e.rows, T), group=np.tile(e.group, T), strata=np.tile(e.strata, T),
            weight=np.tile(e.weight, T), stabilized=np.tile(e.stabilized, T),
            covariates=[(a, b, np.tile(c, T)) for a, b, c in e.covariates], law=None, denominators=None)
        t = time.time(); cells3(f, bigbase); tt += time.time() - t
        del f; gc.collect()
    print("T", T, "cells3", round(tt, 2))
