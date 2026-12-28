"""random_laws.py MECHANISM LAWS SEED: a search over random one-visit laws, exact and without the library.

Four groups with random shares, treatment probabilities and outcome shifts, a normal outcome with sd 1 and a constant outcome model.
The clipped LTMLE of `always` is then the weighted mean of the followers, so counts, means and sums of squares per group are enough.
MECHANISM is `right` (the true probabilities), `cells` (empirical), or `low` (one group's fitted probability is 1 to 1000 times too small, and
that group's mean is the truth, so the unclipped fit stays consistent).  800 draws a law.
Prints, over laws where a rule adds at least 5% of the draws and the unclipped fit covers .92 or more on them, the coverage of the added draws."""
import sys, numpy as np, pandas as pd
mode, L, seed = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); r = np.random.default_rng([345, seed]); D = 800; out = []
for law in range(L):
    n = int(np.exp(r.uniform(np.log(1000), np.log(50000)))); p = np.exp(r.uniform(np.log(5 / n), np.log(.15), 3)); p = np.r_[1 - p.sum(), p]
    g = np.r_[r.uniform(.3, .7), np.exp(r.uniform(np.log(.002), np.log(.5), 3))]; mu = np.r_[0, r.choice([0, 1], 3, p=[.3, .7]) * r.uniform(-5, 5, 3)]; b = np.exp(r.uniform(np.log(.01), np.log(.4)))
    if g[0] <= b * 1.2: continue
    N = r.multinomial(n, p, D); K = r.binomial(N, g); fac = np.ones(4)
    if mode == "low": mu[1] = (p @ mu - p[1] * mu[1]) / (1 - p[1]); fac[1] = 10 ** r.uniform(-3, 0)
    m = mu + r.standard_normal((D, 4)) / np.sqrt(np.maximum(K, 1)); SS = r.chisquare(np.maximum(K - 1, 1e-9)) * (K > 1)
    gh = np.where(K > 0, K / np.maximum(N, 1), 0) if mode == "cells" else np.broadcast_to(g, (D, 4)) * fac; gh = np.where(gh > 0, gh, 1e-12); gb = np.maximum(gh, b); ok = K > 0
    def est(G):
        w = np.where(ok, 1 / G, 0); psi = (w * K * m).sum(1) / (w * K).sum(1); e2 = K * (m - psi[:, None]) ** 2 + SS; return w, psi, e2, np.sqrt((w ** 2 * e2).sum(1)) / n
    w, psi, e2, se = est(gb); w0, psi0, _, se0 = est(gh); truth = p @ mu
    o = np.where(ok, 1 / gh - 1 / gb, 0); mO = (o * K * (m - psi[:, None])).sum(1) / n; raw = np.sqrt(np.maximum((w0 ** 2 * e2).sum(1) / n - mO ** 2, 0) / n); R = se / np.sqrt(raw ** 2 + mO ** 2)
    mass = (N * (1 - gh / gb)).sum(1) / n; a = (w * e2).sum(1) / (w * K).sum(1); c = o > 0
    q = lambda W: np.where((W * K).sum(1) > 0, (W * e2).sum(1) / np.maximum((W * K).sum(1), 1e-300), 0)
    one, plain = q(o), q(c * 1.0); cap = np.maximum(plain, np.max([q(np.minimum(o, np.sort(o, 1)[:, [j]])) for j in range(4)], axis=0)); top = o.max(1) / np.maximum((o * K).sum(1), 1e-300)
    C = {k: mass * np.sqrt(np.maximum(a, v)) / se for k, v in dict(rev14=one, plain=np.maximum(one, plain), caps=np.maximum(one, cap)).items()}; C["conc"] = np.where(top > .5, np.inf, C["rev14"])
    k_all = np.maximum((c * K).sum(1), 1); keff = 1 / np.maximum(top, 1e-300); some = (c * K).sum(1) > 0
    b_all = (raw / se > 1 + C["rev14"] / np.sqrt(k_all) + 1e-9)[some]; b_eff = (raw / se > 1 + C["rev14"] / np.sqrt(keff) + 1e-9)[some]
    head = mass[some] >= ((o * K).sum(1) / n)[some]; clipshare = (c * K).sum(1) / np.maximum(K.sum(1), 1); C["main"] = np.where(clipshare <= .05, 0, np.inf); C["alone"] = np.full(D, np.inf)
    cov, open_ = abs(psi - truth) <= 1.96 * se, abs(psi0 - truth) <= 1.96 * se0; low = R < .95; row = dict(law=law, n=n, b=b, ratio=(~low).mean(), all=cov.mean(), open=open_.mean(), followers=np.median((c * K).sum(1)), p=np.round(p, 4), g=np.round(g, 4), fac=round(fac[1], 4), mu=np.round(mu, 1))
    row |= dict(b_all=b_all.mean() if some.any() else np.nan, b_eff=b_eff[head].mean() if head.any() else np.nan, keff=np.median(keff[some]) if some.any() else np.nan, main_all=(clipshare <= .05).mean())
    for k, v in C.items():
        t = (v < .65) if k == 'main' else ~low | (v < .65); row |= {k + '_T': t.mean(), k + '_Tcov': cov[t].mean() if t.any() else np.nan, k + '_Topen': open_[t].mean() if t.any() else np.nan, k + '_L': (~t).mean(), k + '_Lcov': cov[~t].mean() if (~t).any() else np.nan}
        s = low & (v < .65); row |= {k: s.mean(), k + "_cov": cov[s].mean() if s.any() else np.nan, k + "_open": open_[s].mean() if s.any() else np.nan}
    out.append(row)
T = pd.DataFrame(out); print("##", mode, "laws", len(T))
for k in ("rev14", "plain", "caps", "conc"):
    G = T[(T[k] >= .05) & (T[k + "_open"] >= .92)]; v = G[k + "_cov"]; print(f"{k:6s} laws that gain 5%: {len(G)}, mean gain {G[k].mean():.3f}; coverage of the added: mean {v.mean():.3f}, 5% point {v.quantile(.05):.3f}, 1% point {v.quantile(.01):.3f}, worst {v.min():.3f}; laws under .85: {(v < .85).sum()}, under .70: {(v < .7).sum()}")
print("the variance bound fails in a share of draws: k = followers %.4f, k = effective %.4f (draws whose mass is at least the followers' own)" % (T.b_all.mean(), T.b_eff.mean()))
U = T[T.open >= .92]; print("laws where the unclipped fit covers .92:", len(U))
for k in ("main", "alone", "rev14", "plain"):
    H = U[(U[k + "_T"] >= .05) & (U[k + "_Topen"] >= .92)]; bad = H[k + "_Tcov"]; Z = U[(U[k + "_L"] >= .05) & (U[k + "_Lcov"] >= .925)]
    print(f"  {k:6s} shown {U[k + '_T'].mean():.3f}; laws whose shown intervals cover under .90 {(bad < .90).mean():.4f}, .85 {(bad < .85).mean():.4f}, .70 {(bad < .70).mean():.4f}; laws that lose over 5% of draws which cover .925 {len(Z) / len(U):.3f}, mean loss there {Z[k + '_L'].mean():.3f}")
G = T[(T.rev14 >= .05) & (T.rev14_open >= .92)].sort_values("rev14_cov"); pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 60); print(G[["n", "b", "fac", "p", "g", "mu", "followers", "keff", "ratio", "rev14", "rev14_cov", "rev14_open", "plain", "conc"]].head(3).round(3).to_string())
