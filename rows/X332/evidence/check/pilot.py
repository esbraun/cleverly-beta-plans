"""shipped_pilot.py of the row with other effect learners and mechanisms.
python pilot.py OUT.csv SECONDS N LAW FOLDS SEED EFFECT GMODE. LAW: a name of regret_pilot, or c<number> for a constant logit effect.
EFFECT: int (one treatment coefficient, as a main-terms model y ~ a + w), main (as shipped), hinge. GMODE: known, trunc (strong mechanism, denominators truncated at .025), est (strong=no, logistic fit per fold)."""
import os, sys, time
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ[k] = "1"
sys.path[:0] = ["rows/X332/evidence", "rows/X331/evidence"]
import numpy as np, pandas as pd
from scipy.special import expit
import regret_pilot as r
from shipped_pilot import newton, mover
f, sec, n, law, V, seed, eff, gm = sys.argv[1], float(sys.argv[2]), int(sys.argv[3]), sys.argv[4], int(sys.argv[5]), int(sys.argv[6]), sys.argv[7], sys.argv[8]
if law[0] == "c" and law[1:].replace(".", "").isdigit(): r.BLIPS[law] = lambda w, c=float(law[1:]): c + 0 * w
def own_of(x): 
    o = np.ones(len(x))
    return np.column_stack({"int": [o], "main": [o, x], "bic": [o, x], "hinge": [o, np.maximum(x[:, 0] - .2, 0)]}[eff])
G = (lambda x: expit(2.6 * x[:, 0] - 2.6 * x[:, 1] )) if gm == "trunc" else r.g1
p = int(os.environ.get('NP', 2)); w = (np.arange(4000) + .5) / 2000 - 1; tx = np.concatenate([np.column_stack([w, 0 * w + z]) for z in (0, 1)])
if p > 2: tx = r.covariates(np.random.default_rng([332, n, p]), 20000, p)
q00 = r.q0(0., tx, law); tb = r.q0(1., tx, law) - q00; to = own_of(tx)
def fitq(d, y, start, k):
    if eff != "bic": return newton(d, y, start)
    best = None
    for j in (k, k + 1, d.shape[1]):
        t = newton(d[:, :j], y, start[:j] * (j == d.shape[1])); e = d[:, :j] @ t; dev = 2 * np.sum(np.logaddexp(0, e) - y * e) + np.log(len(y)) * j
        if best is None or dev < best[0]: best = (dev, np.append(t, np.zeros(d.shape[1] - j)))
    return best[1]
def one(seed):
    rng = np.random.default_rng([3330, seed, n]); x = r.covariates(rng, n, p); g0 = G(x); a = rng.binomial(1, g0) * 1.; y = rng.binomial(1, r.q0(a, x, law)) * 1.; at = rng.permutation(n) % V
    b = r.basis(x, "main"); own = own_of(x); k = b.shape[1]; d = np.column_stack([b, a[:, None] * own]); rows = np.arange(n); full = fitq(d, y, np.zeros(d.shape[1]), k)
    ga, gn = g0, 1 - g0
    if gm == "trunc": ga, gn = np.maximum(g0, .025), np.maximum(1 - g0, .025)
    if gm == "est":
        fg = newton(b, a, np.zeros(k)); ga = np.empty(n)
        for v in range(V): ga[at == v] = expit(b[at == v] @ newton(b[at != v], a[at != v], fg))
        gn = 1 - ga
    B = np.column_stack([fitq(d[at != v], y[at != v], full, k) for v in range(V)]); E0 = b @ B[:k]; E1 = E0 + own @ B[k:]; e0, e1 = E0[rows, at], E1[rows, at]; rule = (e1 > e0) * 1.
    def mean_of(q):
        eta = np.where(q == 1, e1, e0); hd = 1 / np.where(q == 1, ga, gn); h = (a == q) * hd; size = np.bincount(at)[at]; ww = n / (V * size); eps = 0.
        for _ in range(50):
            p = expit(eta + eps * hd); s = np.sum(ww * h * (y - p)) / np.sum(ww * h * hd * p * (1 - p)); eps += s
            if abs(s) < 1e-12: break
        p = expit(eta + eps * hd); m = np.bincount(at, p) / np.bincount(at); return m.mean(), (h * (y - p) + p - m[at]) / size / V
    parts = [mean_of(q) for q in (rule, 0 * rule, 0 * rule + 1)]
    D1 = a / ga * (y - expit(e1)) + expit(e1); D0 = (1 - a) / gn * (y - expit(e0)) + expit(e0); D = np.where(rule == 1, D1, D0)
    A = np.zeros((V, V)); idx = [np.flatnonzero(at == v) for v in range(V)]
    for u in range(V):
        for v in range(u + 1, V):
            m = (at != u) & (at != v); t = fitq(d[m], y[m], full, k)
            for s, o in ((v, u), (u, v)): i = idx[s]; A[s, o] = np.mean(D[i] - np.where(own[i] @ t[k:] > 0, D1[i], D0[i]))
    val = np.mean([np.mean(tb * (to @ c[k:] > 0)) for c in B.T]); o = dict(law=law, eff=eff, g=gm, V=V, n=n, seed=seed, raw=np.sum(A * A.T) / V**2, sq=np.sum(A * A) / V**2)
    tgt = (q00.mean() + val, val, val - tb.mean()); v1 = np.sum(parts[0][1]**2); C = max(o["raw"], 0)
    for j, nm in enumerate(("value", "none", "all")):
        o[nm + "_err"] = parts[0][0] - (parts[j][0] if j else 0) - tgt[j]; vd = np.sum((parts[0][1] - (parts[j][1] if j else 0))**2); o[nm + "_var"] = vd
        if j:
            v0 = np.sum(parts[j][1]**2)
            for tag, c in (("", C if vd > 1e-14 else 0), ("_today", 0)):
                lo, hi = mover(parts[0][0], v1 + c, parts[j][0], v0, (v1 + v0 - vd) / (2 * np.sqrt((v1 + c) * v0))); o[nm + "_mover" + tag] = lo - 1e-9 <= tgt[j] <= hi + 1e-9
    for j, nm in ((1, "p0"), (2, "p1")): o[nm + "_err"] = parts[j][0] - q00.mean() - (j - 1) * tb.mean(); o[nm + "_var"] = np.sum(parts[j][1]**2)
    o["effect_sd"] = np.std([D1[i].mean() - D0[i].mean() for i in idx], ddof=1); o["effect"] = tb.mean(); return o
t0, q = time.time(), []
while time.time() - t0 < sec: q.append(one(seed)); seed += 1
pd.DataFrame(q).to_csv(f, index=False)
