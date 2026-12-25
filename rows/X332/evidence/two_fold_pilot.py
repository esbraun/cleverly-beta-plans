"""X332: the covariance between the folds behind `ey_learned_rule`, and two estimates of it.

python two_fold_pilot.py OUT.csv SECONDS JOBS N P LAW LEARNER(main|bic) [FOLDS] [FIRST_SEED]
Fold-evaluated plug-in learned-rule fit, known mechanism, as X331's regret_pilot.py.
With F_v the error of fold v's value, E[F_u F_v] = E[T_uv T_vu], T_vu the part of F_v that is due to
fold u: F_v less the same with the fit that leaves out both folds.
extra_two    sum over pairs with the leave-two-folds-out fits
extra_one    the same with the two-fold blip read off the fold blips (no further fit)
"""
import os, sys, time
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ[k] = "1"
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "X331", "evidence"))
from multiprocessing import Pool
import numpy as np, pandas as pd
from scipy.special import expit
import regret_pilot as r

def bicfit(d, y, p, kind):
    k = 1 + p
    sets = [list(range(k)), list(range(k + 1)), list(range(d.shape[1]))]
    best = None
    for s in sets:
        t = r.fit(d[:, s], y); e = d[:, s] @ t
        dev = 2 * np.sum(np.logaddexp(0, e) - y * e) + (np.log(len(y)) if kind == "bic" else 2) * len(s)
        if best is None or dev < best[0]:
            full = np.zeros(d.shape[1]); full[s] = t; best = (dev, full)
    return best[1]

def one(args):
    seed, n, p, law, kind, V, test = args
    rng = np.random.default_rng([332, seed, n, p])
    x = r.covariates(rng, n, p); g = r.g1(x)
    a = rng.binomial(1, g).astype(float); y = rng.binomial(1, r.q0(a, x, law)).astype(float)
    at = rng.permutation(n) % V
    b = r.basis(x, "main"); k = b.shape[1]; d = np.column_stack([b, a[:, None] * b])
    F = (lambda m: r.fit(d[m], y[m])) if kind == "main" else (lambda m: bicfit(d[m], y[m], p, kind))
    def arms(t): e0 = b @ t[:k]; return e0, e0 + b @ t[k:]
    B = [F(at != v) for v in range(V)]
    E = [arms(t) for t in B]; rows = np.arange(n)
    e0 = np.column_stack([e[0] for e in E]); e1 = np.column_stack([e[1] for e in E])
    blip = expit(e1) - expit(e0)
    rule = (blip[rows, at] > 0).astype(float)
    H0, H1 = 1 / (1 - g), 1 / g
    regs = [rule, 0 * rule, 0 * rule + 1]
    parts = [r.mean_of(q, e0[rows, at], e1[rows, at], g, a, y, at, V) for q in regs]
    def D(eta0, eta1, m, dd):   # uncentred curve, untargeted
        q = expit(np.where(dd == 1, eta1[m], eta0[m]))
        return (a[m] == dd) * np.where(dd == 1, H1[m], H0[m]) * (y[m] - q) + q
    bbar = blip.mean(1); ev = blip - bbar[:, None]
    bt = r.q0(1.0, x, law) - r.q0(0.0, x, law)
    fm = [at == v for v in range(V)]
    T2 = np.zeros((3, 3, V, V)); T1 = np.zeros((3, V, V))  # (centering, regime)
    c = (V - 1) / (V - 2) if V > 2 else 0
    for u in range(V):
        for v in range(u + 1, V):
            z0, z1 = arms(F((at != u) & (at != v))); bz = expit(z1) - expit(z0); dz = (bz > 0) * 1.0
            lin = ((bbar + c * (ev[:, u] + ev[:, v])) > 0) * 1.0
            for s, o in ((v, u), (u, v)):
                m = fm[s]; ds = (blip[:, s] > 0) * 1.0
                val = D(e0[:, s], e1[:, s], m, ds[m]).mean() - D(z0, z1, m, dz[m]).mean()
                st = [0] + [D(e0[:, s], e1[:, s], m, np.full(m.sum(), z)).mean() - D(z0, z1, m, np.full(m.sum(), z)).mean() for z in (0., 1.)]
                cen = [np.mean((ds - dz) * w) for w in (bt, bbar, 0 * bbar)]
                for i in range(3):
                    for j in range(3): T2[i, j, s, o] = val - cen[i] - st[j]
                delta = D(e0[:, s], e1[:, s], m, np.ones(m.sum())) - D(e0[:, s], e1[:, s], m, np.zeros(m.sum()))
                raw = np.mean((ds[m] - lin[m]) * delta)
                for i, w in enumerate((bt, bbar, 0 * bbar)): T1[i, s, o] = raw - np.mean((ds - lin) * w)
    tb = r.q0(1.0, test[:, 1:], law) - r.q0(0.0, test[:, 1:], law); q00 = r.q0(0.0, test[:, 1:], law).mean()
    val = np.mean([np.mean(tb * (test @ (t[k:]) > 0)) for t in B])
    s = np.sqrt((ev ** 2).sum(1)); from scipy.stats import norm
    out = dict(law=law, learner=kind, folds=V, n=n, p=p, seed=seed, U=np.mean(2 * norm.cdf(-np.abs(bbar) / np.maximum(s, 1e-12))))
    tgt = [q00 + val, val, val - tb.mean()]
    for j, nm in enumerate(("value", "none", "all")):
        psi = parts[0][0] - (parts[j][0] if j else 0); cur = parts[0][1] - (parts[j][1] if j else 0)
        out[nm + "_err"] = psi - tgt[j]; out[nm + "_var"] = np.sum(cur ** 2)
        for i, cn in enumerate(("true", "bar", "raw")):
            out[f"{nm}_two_{cn}"] = np.sum(T2[i, j] * T2[i, j].T) / V ** 2
            if j == 0: out[f"one_{cn}"] = np.sum(T1[i] * T1[i].T) / V ** 2
    return out

if __name__ == "__main__":
    f, sec, jobs, n, p, law, kind = sys.argv[1], float(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), sys.argv[6], sys.argv[7]
    V = int(sys.argv[8]) if len(sys.argv) > 8 else 10; seed = int(sys.argv[9]) if len(sys.argv) > 9 else 0
    if p == 2:
        w = (np.arange(4000) + .5) / 2000 - 1; test = np.concatenate([np.column_stack([1 + 0 * w, w, 0 * w + z]) for z in (0, 1)])
    else: test = r.basis(r.covariates(np.random.default_rng([332, n, p]), 20000, p), "main")
    t0, rows = time.time(), []
    with Pool(jobs) as pool:
        while time.time() - t0 < sec:
            rows += pool.map(one, [(s, n, p, law, kind, V, test) for s in range(seed, seed + 8 * jobs)]); seed += 8 * jobs
    pd.DataFrame(rows).to_csv(f, index=False)
