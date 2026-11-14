import numpy as np
import cleverly.learners.density as dm
from cleverly.learners.density import ConditionalDensity, MixedDensity, _lookup, _lookup_mean
rng = np.random.default_rng(5)
worst = {}
for trial in range(300):
    B = rng.integers(3, 15)
    widths = rng.uniform(0.05, 2.0, B)
    e = np.concatenate([[0.0], np.cumsum(widths)]) + rng.normal()
    n = 6
    p = rng.dirichlet(np.ones(B) * rng.uniform(0.3, 3), n)
    # some floored entries
    mask = rng.random((n, B)) < 0.15
    p[mask] = 10 ** rng.uniform(-14, -9, mask.sum())
    p /= p.sum(1, keepdims=True)
    occ = rng.random(B) < 0.85
    use_support = trial % 2 == 0
    if use_support:
        lo = e[0] + rng.uniform(-0.5, 0.4, n) * (e[-1] - e[0])
        hi = lo + rng.uniform(0.05, 1.2, n) * (e[-1] - e[0])
        sup = (lo, hi)
    else:
        sup = None
    d = ConditionalDensity(p, e, occ, sup)
    tot = d.mass_between(np.full(n, e[0] - 1), np.full(n, e[-1] + 1))
    integ = d.integrated()
    # numeric integral of density_at on fine grid split at edges, centres and support bounds
    pts = [e, 0.5 * (e[:-1] + e[1:])]
    if sup is not None:
        pts += [sup[0], sup[1]]
    x, w = np.polynomial.legendre.leggauss(40)
    num = np.zeros(n)
    for r in range(n):
        brk = np.unique(np.clip(np.concatenate([np.atleast_1d(q if np.ndim(q)==1 and q.size!=n else q) for q in pts]), e[0], e[-1]))
        if sup is not None:
            # also effective centres
            l, u = sup[0][r], sup[1][r]
            le, ri = np.maximum(e[:-1], l), np.minimum(e[1:], u)
            brk = np.unique(np.concatenate([brk, np.clip(0.5*(le+ri), e[0], e[-1]), np.clip([l,u], e[0], e[-1])]))
        for a, b in zip(brk[:-1], brk[1:]):
            xx = 0.5*(b-a)*x + 0.5*(b+a)
            vals = np.array([d.density_at(np.where(np.arange(n)==r, v, e[0]))[r] for v in xx])
            num[r] += 0.5*(b-a)*np.sum(w*vals)
    # consistency of _lookup and _lookup_mean
    v = rng.uniform(e[0]-0.2, e[-1]+0.2, n)
    lk = _lookup(p, e, occ, d.support, v)[:, 0]
    lo2, hi2 = v - 0.3, v + 0.7
    lm = _lookup_mean(p, e, occ, d.support, lo2, hi2)[:, 0] * 1.0
    overl = np.ones(n,bool) if sup is None else ((sup[1] > e[0]) & (sup[0] < e[-1]) & (np.array([p[i][(np.minimum(e[1:],sup[1][i])>np.maximum(e[:-1],sup[0][i]))].sum() for i in range(n)])>1e-9))
    bad = (np.abs(tot-1) > 1e-9) & overl
    if bad.any():
        r = int(np.flatnonzero(bad)[0])
        info = (trial, r, tot[r], integ[r], None if sup is None else (sup[0][r]-e[0], sup[1][r]-e[0], e[-1]-e[0]), occ.astype(int), np.round(p[r],4))
        if not hasattr(dm, "_seen"): dm._seen = []
        dm._seen.append(info)
    for k, val in {"mass_total": np.max(np.abs(tot - 1)), "integrated": np.max(np.abs(integ - 1)),
                   "numeric": np.max(np.abs(num - tot) / np.maximum(tot, 1e-300)),
                   "lookup": np.max(np.abs(lk - d.density_at(v))),
                   "lookup_mean": np.max(np.abs(lm - d.mass_between(lo2, hi2)))}.items():
        worst[k] = max(worst.get(k, 0), float(val))
    # rows whose support holds no positive mass at all?
print(worst)
for i in getattr(dm,'_seen',[])[:6]: print(i)
print(len(getattr(dm,'_seen',[])))
