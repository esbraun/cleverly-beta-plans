"""X332: flexible learners. Compares the no-refit estimate with the leave-two-folds-out one, draw by draw.
python flexible_pilot.py OUT SECONDS _ N P LAW LEARNER(forest|boost|lasso|main) FOLDS SEED"""
from two_fold_pilot import *
def one(args):
    seed, n, p, law, kind, V, test = args
    rng = np.random.default_rng([3323, seed, n, p]); x = r.covariates(rng, n, p); g = r.g1(x)
    a = rng.binomial(1, g).astype(float); y = rng.binomial(1, r.q0(a, x, law)).astype(float); at = rng.permutation(n) % V
    xs = np.vstack([x, test[:, 1:]])
    def arms(m, s):
        if kind == "main":
            b = r.basis(x, "main"); t = r.fit(np.column_stack([b, a[:, None] * b])[m], y[m]); bb = r.basis(xs, "main"); k = b.shape[1]
            e0 = bb @ t[:k]; q0, q1 = expit(e0), expit(e0 + bb @ t[k:])
        else: q0, q1 = r.Black(kind, x[m], a[m], y[m], s).arms(xs)
        return np.clip(q0, 1e-4, 1-1e-4), np.clip(q1, 1e-4, 1-1e-4)
    Q = [arms(at != v, v) for v in range(V)]
    B = np.column_stack([q[1][:n] - q[0][:n] for q in Q]); bbar = B.mean(1); ev = B - bbar[:, None]; c = (V-1)/(V-2)
    def D(q, m, d): qq = np.where(d == 1, q[1][:n][m], q[0][:n][m]); return (a[m] == d) / np.where(d == 1, g[m], 1 - g[m]) * (y[m] - qq) + qq
    one_, two, twoq = np.zeros((V, V)), np.zeros((V, V)), np.zeros((V, V)); fm = [at == v for v in range(V)]
    for u in range(V):
        for v in range(u + 1, V):
            z = arms((at != u) & (at != v), 100 + u * V + v); bz = (z[1] - z[0])[:n]
            for s, o in ((v, u), (u, v)):
                m = fm[s]; ds = (B[m, s] > 0) * 1.; lin = (bbar[m] + c * (ev[m, u] + ev[m, v]) > 0) * 1.; dz = (bz[m] > 0) * 1.
                one_[s, o] = np.mean(D(Q[s], m, ds) - D(Q[s], m, lin)); two[s, o] = np.mean(D(Q[s], m, ds) - D(Q[s], m, dz)); twoq[s, o] = np.mean(D(Q[s], m, ds) - D(z, m, dz))
    rows = np.arange(n); e = [np.column_stack([np.log(q[j][:n] / (1 - q[j][:n])) for q in Q]) for j in (0, 1)]
    rule = (B[rows, at] > 0) * 1.
    psi, cur = r.mean_of(rule, e[0][rows, at], e[1][rows, at], g, a, y, at, V)
    tb = r.q0(1., xs[n:], law) - r.q0(0., xs[n:], law)
    tgt = r.q0(0., xs[n:], law).mean() + np.mean([np.mean(tb * (q[1][n:] > q[0][n:])) for q in Q])
    S = lambda T: np.sum(T * T.T) / V**2
    return dict(law=law, learner=kind, folds=V, n=n, p=p, seed=seed, err=psi - tgt, var=np.sum(cur**2), one=S(one_), two=S(two), twoq=S(twoq), sq=np.sum(two * two) / V**2)
if __name__ == "__main__":
    f, sec, n, p, law, kind, V, seed = sys.argv[1], float(sys.argv[2]), int(sys.argv[4]), int(sys.argv[5]), sys.argv[6], sys.argv[7], int(sys.argv[8]), int(sys.argv[9])
    import warnings; warnings.filterwarnings("ignore")
    test = r.basis(r.covariates(np.random.default_rng([332, n, p]), 4000, p), "main"); t0, rows = time.time(), []
    while time.time() - t0 < sec: rows.append(one((seed, n, p, law, kind, V, test))); seed += 1
    d = pd.DataFrame(rows); d.to_csv(f, index=False); mv = d["var"].mean(); w = lambda c: np.mean(d.err**2 < 3.8415*(d["var"] + d[c].clip(lower=0)))
    print(kind, law, f"n={n} p={p} V={V} draws={len(d)} need={(d.err**2).mean()/mv-1:.2f}(se {(d.err**2).std()/mv/len(d)**.5:.2f}) " + " ".join(f"{c}={d[c].mean()/mv:.2f}(se {d[c].std()/mv/len(d)**.5:.2f}) cov {w(c):.3f}" for c in ("one", "two", "twoq")), f"today {np.mean(d.err**2<3.8415*d['var']):.3f} corr={d.one.corr(d.two):.2f}", flush=True)
