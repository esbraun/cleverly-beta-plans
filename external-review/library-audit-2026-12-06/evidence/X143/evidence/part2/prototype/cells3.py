import numpy as np
from cleverly.sensitivity.balance import _weighted_moments
CAP = 2**22

def bm(X, w):  # X F-ordered (k, c); same operation order as _weighted_moments per column
    total = float(w.sum())
    mean = np.sum(w[:, None] * X, axis=0) / total
    spread = total - float(np.sum(w**2)) / total
    if spread <= 0:
        return mean, np.full(X.shape[1], np.nan)
    d = X - mean; np.square(d, out=d); d *= w[:, None]
    return mean, np.sum(d, axis=0) / spread

def cells3(e, base):
    out = []
    read = e.rows & (e.group >= 0); idx = np.flatnonzero(read)
    idx = idx[np.argsort(e.strata[idx], kind="stable")]
    cuts = np.flatnonzero(np.diff(e.strata[idx])) + 1
    bw = base * e.weight; bs = base * e.stabilized
    others = sorted(c for c in e.labels if c != e.reference)
    C = len(e.covariates)
    M = np.empty((base.shape[0], C))           # one C-ordered copy per exposure
    for j, (_, _, col) in enumerate(e.covariates):
        M[:, j] = col
    finite_cols = np.isfinite(M).all(axis=0)   # columns with no missing value anywhere
    for run in np.split(idx, cuts):
        g = e.group[run]; ref = run[g == e.reference]
        for code in others:
            grp = run[g == code]
            if grp.size == 0 or ref.size == 0:
                continue
            sets = (grp, ref)
            res_ = [[None] * C for _ in range(2)]; resw = [[None] * C for _ in range(2)]
            for s, ix in enumerate(sets):
                step = max(1, CAP // ix.size)
                b_ix, bw_ix = base[ix], bw[ix]
                for start in range(0, C, step):
                    stop = min(C, start + step)
                    X = np.asfortranarray(M[ix, start:stop])
                    ok = finite_cols[start:stop] | np.isfinite(X).all(axis=0)
                    m, v = bm(X, b_ix); mw, vw = bm(X, bw_ix)
                    for j in range(stop - start):
                        c = start + j
                        if ok[j]:
                            res_[s][c] = (float(m[j]), float(v[j])); resw[s][c] = (float(mw[j]), float(vw[j]))
                        else:
                            col = X[:, j]; f = np.isfinite(col)
                            if f.any():
                                res_[s][c] = _weighted_moments(col[f], b_ix[f]); resw[s][c] = _weighted_moments(col[f], bw_ix[f])
                            else:
                                res_[s][c] = False
            u = run[(g == code) | (g == e.reference)]
            full = (u.size, float(base[u].sum()), float(bs[u].sum()))
            cache = {}
            for c in range(C):
                if res_[0][c] is False or res_[1][c] is False:
                    continue
                if finite_cols[c]:
                    pt = full
                else:
                    fu = np.isfinite(M[u, c]); key = fu.tobytes()
                    if key not in cache:
                        uu = u[fu]; cache[key] = (uu.size, float(base[uu].sum()), float(bs[uu].sum()))
                    pt = cache[key]
                out.append((res_[0][c], res_[1][c], resw[0][c], resw[1][c]) + pt)
    del M
    return out
