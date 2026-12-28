"""random_folds.py LAWS SEED FOLDS: random one-visit laws with empirical cell probabilities out of fold, without the library.

Seven groups: one large, three with a random outcome shift and three thin ones (4 to 100 rows) without a shift.  A normal outcome with
sd 1 and a constant outcome model, so `always` is the weighted mean of the followers up to the folds' small differences in the constant.
A group whose training rows hold no follower reads a raw 0.  The unclipped fit is in sample.  400 draws a law.
rev14, full: the reach of the plan and the repair (reach_sizes.py).  alone: the ratio without the reach.  main: 5% of the followers clipped."""
import sys, numpy as np, pandas as pd
L, seed, F = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]); r = np.random.default_rng([347, seed, F]); D = 400; out = []; J = 7
q = lambda W, K, e2: np.where((W * K).sum((1, 2)) > 0, (W * e2).sum((1, 2)) / np.maximum((W * K).sum((1, 2)), 1e-300), 0)
for law in range(L):
    n = int(np.exp(r.uniform(np.log(1000), np.log(50000)))); p = np.r_[np.exp(r.uniform(np.log(20 / n), np.log(.1), 3)), np.exp(r.uniform(np.log(4), np.log(100), 3)) / n]
    if p.sum() > .6: continue
    p = np.r_[1 - p.sum(), p]; g = np.r_[r.uniform(.3, .7), np.exp(r.uniform(np.log(.01), np.log(.5), 6))]; mu = np.r_[0, r.choice([0, 1], 3, p=[.3, .7]) * r.uniform(-5, 5, 3), 0, 0, 0]; b = np.exp(r.uniform(np.log(.01), np.log(.25)))
    if g[0] <= b * 1.2: continue
    N = r.multinomial(n, np.repeat(p / F, F), D).reshape(D, J, F); K = r.binomial(N, g[None, :, None]); m = mu[None, :, None] + r.standard_normal(K.shape) / np.sqrt(np.maximum(K, 1)); SS = r.chisquare(np.maximum(K - 1, 1e-9)) * (K > 1); k1, n1 = K.sum(2, keepdims=True), N.sum(2, keepdims=True)
    gh = (k1 - K) / np.maximum(n1 - N, 1) if F > 1 else K / np.maximum(N, 1); gi = np.broadcast_to(k1 / np.maximum(n1, 1), K.shape); ok = K > 0; gb = np.maximum(gh, b)
    def est(w): psi = (w * K * m).sum((1, 2)) / (w * K).sum((1, 2)); e2 = K * (m - psi[:, None, None]) ** 2 + SS; return psi, e2, np.sqrt((w ** 2 * e2).sum((1, 2))) / n
    w = np.where(ok, 1 / gb, 0); psi, e2, se = est(w); psi0, _, se0 = est(np.where(ok, 1 / np.where(gi > 0, gi, 1), 0)); truth = p @ mu
    z = ok & (gh <= 0); c = ok & (gh > 0) & (gh < b); raw = np.where(gh > 0, 1 / np.where(gh > 0, gh, 1), 0); o = np.where(c, raw - 1 / gb, 0); has0 = z.any((1, 2))
    mO = (o * K * (m - psi[:, None, None])).sum((1, 2)) / n; S = np.sqrt(np.maximum((np.where(ok, raw, 0) ** 2 * e2).sum((1, 2)) / n - mO ** 2, 0) / n); R = np.where(has0, 0, se / np.sqrt(S ** 2 + mO ** 2))
    mass = (N * np.maximum(1 - gh / gb, 0)).sum((1, 2)) / n; a, s0, s1, s2 = q(w, K, e2), q(z * 1.0, K, e2), q(o, K, e2), q((z | c) * 1.0, K, e2)
    C = {"main": np.where(((z | c) * K).sum((1, 2)) <= .05 * K.sum((1, 2)), 0, np.inf), "alone": np.full(D, np.inf), "rev14": mass * np.sqrt(np.maximum(a, np.where(has0, s0, s1))) / se, "full": mass * np.sqrt(np.maximum.reduce([a, s0, s1, s2])) / se}
    cov, un = abs(psi - truth) <= 1.96 * se, abs(psi0 - truth) <= 1.96 * se0; low = R < .95; row = dict(n=n, b=b, open=un.mean(), zero=has0.mean())
    for k, v in C.items():
        t = (v < .65) if k == "main" else ~low | (v < .65); s = low & (v < .65)
        for x, u in (("T", t), ("L", ~t), ("A", s)): row |= {k + x: u.mean(), k + x + "c": cov[u].mean() if u.any() else np.nan, k + x + "o": un[u].mean() if u.any() else np.nan}
    out.append(row)
T = pd.DataFrame(out); U = T[T.open >= .92]; print("## folds", F, "laws", len(T), "| unclipped covers .92 in", len(U), "| draws with a raw 0 %.3f" % U.zero.mean())
for k in C:
    H = U[(U[k + "T"] >= .05) & (U[k + "To"] >= .92)]; v = H[k + "Tc"]; Z = U[(U[k + "L"] >= .05) & (U[k + "Lc"] >= .925)]; G = U[(U[k + "A"] >= .05) & (U[k + "Ao"] >= .92)][k + "Ac"]
    print(f"  {k:6s} shown {U[k + 'T'].mean():.3f}; laws whose shown intervals cover under .90 {(v < .9).mean():.4f}, .85 {(v < .85).mean():.4f}, .70 {(v < .7).mean():.4f}, worst {v.min():.3f}; laws losing over 5% of draws that cover .925 {len(Z) / len(U):.3f}" + (f"; added in {len(G)} laws: mean {G.mean():.3f}, 5% point {G.quantile(.05):.3f}, 1% point {G.quantile(.01):.3f}" if len(G) and k in ("rev14", "full") else ""))
