# Leaner record build at 100k: row-blocked fill, all-finite columns grouped without per-column bytes,
# ptp and layout from row gathers of M. Checks patterns/positions/constant flags and layout matrices
# against today's construction at T=1.
import sys, pickle, warnings, time, gc, dataclasses
warnings.simplefilter("ignore")
import numpy as np
R = "/tmp/claude-0/-home-user/5b2ac308-9873-57f8-a3ad-b2d9ab73ba19/scratchpad/rev2/"
res = pickle.load(open(R + "res20000.pkl", "rb"))
from cleverly.sensitivity import balance_time as bt
T = int(sys.argv[1]); data = res.data
exps, _ = bt.longitudinal_exposures(data, res.mechanism, tuple(res.config.g_bounds), feedback=True)
base = np.tile(np.asarray(data.weights, float), T)
tf = tr = tl = 0.0; bad = 0
for e0 in exps:
    if e0.law is None: continue
    e = e0 if T == 1 else dataclasses.replace(e0, rows=np.tile(e0.rows, T), group=np.tile(e0.group, T), strata=np.tile(e0.strata, T),
        covariates=[(a, b, np.tile(c, T)) for a, b, c in e0.covariates])
    read = e.rows & (e.group >= 0); C = len(e.covariates); n = base.shape[0]
    t = time.time(); M = np.empty((n, C))
    for r in range(0, n, 4096):
        blk = M[r:r + 4096]
        for j, (_, _, col) in enumerate(e.covariates): blk[:, j] = col[r:r + 4096]
    fc = np.isfinite(M).all(axis=0); tf += time.time() - t
    t = time.time(); recs = []
    for s in np.unique(e.strata[read]):
        inside = np.flatnonzero(read & (e.strata == s))
        groups = {}
        allk = np.ones(inside.size, bool).tobytes()
        sub = None
        for j in range(C):
            if fc[j]:
                if inside.size < 2: continue
                key = allk
            else:
                f = np.isfinite(M[inside, j])
                if f.sum() < 2: continue
                key = f.tobytes()
            groups.setdefault(key, []).append(j)
        for key, pos in groups.items():
            local = np.frombuffer(key, dtype=bool).copy(); chosen = inside[local]
            g = np.take(M, chosen, axis=0)
            if len(pos) != C: g = g[:, pos]
            const = np.ptp(g, axis=0) == 0.0
            recs.append((s, inside, local, chosen, pos, const))
            del g
    tr += time.time() - t
    t = time.time()
    for s, inside, local, chosen, pos, const in recs:
        g = np.take(M, chosen, axis=0)
        if len(pos) != C: g = np.ascontiguousarray(g[:, pos])
        b = base[chosen]; tot = float(b.sum()); g -= (b @ g) / tot
        if T == 1:
            m0 = np.column_stack([e.covariates[p][2][chosen] for p in pos]); c0 = (b @ m0) / tot
            if not np.array_equal(m0 - c0, g, equal_nan=True) or not (np.ptp(m0, axis=0) == 0.0).tolist() == const.tolist(): bad += 1
        del g
    tl += time.time() - t
    if T == 1:  # compare grouping with today's
        for s in np.unique(e.strata[read]):
            inside = np.flatnonzero(read & (e.strata == s)); g2 = {}
            for p, (_, _, v) in enumerate(e.covariates):
                f = np.isfinite(v[inside])
                if f.sum() < 2: continue
                g2.setdefault(f.tobytes(), []).append(p)
            mine = [(r[2].tobytes(), r[4]) for r in recs if r[0] == s]
            if mine != list(g2.items()): bad += 1
    del M, e, recs; gc.collect()
print("T", T, "fill", round(tf, 2), "records", round(tr, 2), "layouts", round(tl, 2), "mismatches", bad)
