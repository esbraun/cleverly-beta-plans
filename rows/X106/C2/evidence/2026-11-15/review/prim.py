import numpy as np
rng = np.random.default_rng(3)
n, M = 3001, 517
res = {}
# (a) sum over cause axis on row subsets, J=1..3
ok = True
for J in (1, 2, 3):
    x = rng.random((2, J, n, M)) * 1e-2
    full = x.sum(axis=1); fullc = np.cumprod(1.0 - full, axis=-1)
    for c in (1, 3, 7, 64, 1000):
        for s in range(0, n, c):
            sub = np.ascontiguousarray(x[:, :, s:s+c])
            a = sub.sum(axis=1)
            if not (np.array_equal(a, full[:, s:s+c]) and np.array_equal(np.cumprod(1.0 - a, axis=-1), fullc[:, s:s+c])):
                ok = False
res["cause-sum+cumprod row-subset bitwise J<=3"] = ok
# (b) cumsum along last axis on row subsets, forward and reversed views
y = rng.normal(size=(3, n, M))
f1 = np.cumsum(y, axis=-1); f2 = np.cumsum(y[:, :, ::-1], axis=2)[:, :, ::-1]
ok = all(np.array_equal(np.cumsum(y[:, s:s+c].copy(), axis=-1), f1[:, s:s+c]) and
         np.array_equal(np.cumsum(y[:, s:s+c].copy()[:, :, ::-1], axis=2)[:, :, ::-1], f2[:, s:s+c])
         for c in (1, 5, 333) for s in range(0, n, c))
res["cumsum fwd/rev row-subset bitwise"] = ok
# (c) dropping exact-zero columns before cumsum/cumprod/reverse cumsum
keep = rng.random(M) < 0.67; keep[-1] = True
z = rng.random((n, M)) * 1e-2; z[:, ~keep] = 0.0
ok = (np.array_equal(np.cumsum(z, axis=1)[:, keep], np.cumsum(z[:, keep], axis=1)) and
      np.array_equal(np.cumprod(1 - z, axis=1)[:, keep], np.cumprod(1 - z[:, keep], axis=1)) and
      np.array_equal(np.cumsum(z[:, ::-1], axis=1)[:, ::-1][:, keep], np.cumsum(z[:, keep][:, ::-1], axis=1)[:, ::-1]))
res["drop zero columns cumsum/cumprod bitwise"] = ok
# (d) GEMM inner-dimension with zero columns removed (X6 _multinomial_moment flat @ flat.T)
P, b = 4, 200
flat = rng.normal(size=(P, b, M)); flat[:, :, ~keep] = 0.0
A = flat.reshape(P, -1); B = flat[:, :, keep].reshape(P, -1)
res["PV gemm full-grid vs zero-cols-dropped bitwise"] = np.array_equal(A @ A.T, B @ B.T)
res["PV gemm max rel diff"] = float(np.max(np.abs(A @ A.T - B @ B.T) / np.abs(A @ A.T)))
# PV gemm with blocks of different unit counts summed (block plan from M vs M_K)
def blocked(F, bs):
    out = np.zeros((P, P))
    for s in range(0, F.shape[1], bs):
        G = F[:, s:s+bs].reshape(P, -1); out += G @ G.T
    return out
F = rng.normal(size=(P, 1000, 300))
res["PV blocked sum b=100 vs b=150 bitwise"] = np.array_equal(blocked(F, 100), blocked(F, 150))
# (e) dense-weight GEMM row-count invariance (restricted mean)
Wd = rng.random((M, 3)); D = rng.normal(size=(n, M)); FD = D @ Wd
bad = [c for c in (1, 2, 3, 7, 64, 1000) if not all(np.array_equal(D[s:s+c] @ Wd, FD[s:s+c]) for s in range(0, n, c))]
res["dense-weight gemm differs at chunk rows"] = bad
# (f) np.exp contiguous vs strided input
e = rng.normal(size=(n, M)) * 5
ec = np.exp(e); es = np.exp(np.asfortranarray(e)); ev = np.exp(e[:, ::-1])[:, ::-1]
res["exp contiguous == F-order"] = bool(np.array_equal(ec, es)); res["exp contiguous == reversed view"] = bool(np.array_equal(ec, ev))
res["exp contiguous == row-subset"] = all(np.array_equal(np.exp(e[s:s+7]), ec[s:s+7]) for s in range(0, n, 7))
# (g) inf * 0 in tilt of a zero jump
with np.errstate(over="ignore", invalid="ignore"):
    res["tilt of zero jump at increment 710"] = float(np.exp(710.0) * 0.0)
# (h) point-weight own = v @ target_weights with three targets on one column, M vs M_K
v = rng.normal(size=(1, 3)) * np.array([1e-3, 1.0, 1e3])
tw = np.zeros((3, M)); tw[:, 100] = 1.0
o1 = (v @ tw)[0, 100]; o2 = (v @ tw[:, keep | (np.arange(M) == 100)])
res["own gemm same-column 3 targets equal across M"] = bool(o1 == o2[0, np.flatnonzero(keep | (np.arange(M) == 100)).tolist().index(100)])
for k, val in res.items(): print(k, ":", val)
