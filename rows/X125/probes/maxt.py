"""Rev 2 probes: step-down max-T (studentized, Gaussian limit with the estimated correlation)
and the two new laws (Dobriban-like, collinear pair)."""
import numpy as np
from scipy.stats import norm
from vi_law2 import Law, bh, propensity_quantiles
from design_calc import b, pair_terms

def maxt_adjusted(t, draws):
    """Step-down max-T adjusted p-values (Westfall-Young / Romano-Wolf, studentized).

    t: (..., m) absolute statistics; draws: (B, m) absolute null draws |N(0, R)|.
    Successive maxima over the remaining set, made monotone in rank."""
    m = t.shape[-1]
    order = np.argsort(-t, axis=-1)
    ts = np.take_along_axis(t, order, -1)
    out = np.empty_like(t)
    for row in range(t.shape[0]):
        o = order[row]
        # max over the remaining (lower-ranked) set, for each step k
        rem_max = np.maximum.accumulate(draws[:, o[::-1]], axis=1)[:, ::-1]
        p = (rem_max >= ts[row][None, :]).mean(0)
        p = np.maximum.accumulate(p)
        out[row, o] = p
    return out

def oracle_maxt(psi, cov, n, alpha=(0.05, 0.10), datasets=8_000, B=10_000, seed=0):
    sd = np.sqrt(np.diag(cov)); R = cov / np.outer(sd, sd); mu = psi / (sd / np.sqrt(n))
    rng = np.random.default_rng(seed)
    Z = rng.multivariate_normal(mu, R, size=datasets); D = np.abs(rng.multivariate_normal(np.zeros(len(mu)), R, size=B))
    pad = maxt_adjusted(np.abs(Z), D)
    null = np.abs(psi) < 1e-12; res = {}
    for a in alpha:
        rej = pad <= a; V = rej[:, null].sum(1); Rn = rej.sum(1)
        pv = 2 * norm.sf(np.abs(Z)); rbh = bh(pv, a); Vb = rbh[:, null].sum(1); Rb = rbh.sum(1)
        res[a] = dict(fwer=(V > 0).mean(), fdr=np.where(Rn > 0, V / np.maximum(Rn, 1), 0).mean(),
                      power=rej[:, ~null].mean(0).round(3).tolist(),
                      bh_fdr=np.where(Rb > 0, Vb / np.maximum(Rb, 1), 0).mean(), bh_power=rbh[:, ~null].mean(0).round(3).tolist())
    return mu, R, res

def new_laws():
    zero = np.zeros(b); L = {}
    # Dobriban-like: nulls X5..X10 mutually negatively associated (positive null-null statistic
    # correlation); signals X1..X4 positively associated with every null (negative
    # null-to-signal correlation); moderate signals.
    J = np.zeros((b, b)); a = np.zeros(b)
    nulls, sig = range(4, 10), range(4)
    for i in nulls:
        for k in nulls:
            if i < k: J[i, k] = J[k, i] = -1.0
    for s in sig:
        for i in nulls: J[s, i] = J[i, s] = 1.0
    a[list(nulls)] = 0.5; a[list(sig)] = -3.0
    beta = np.array([0.36, 0.36, 0.65, 0.65] + [0] * 6)
    L["dobriban_like"] = Law("dobriban_like", b, beta, 0.0, J, zero, a=a)
    J, a = pair_terms([(0, 1)], 6.0)
    L["collinear_pair"] = Law("collinear_pair", b, np.array([0.6] + [0] * 9), 0.0, J, zero, a=a)
    return L

if __name__ == "__main__":
    from design_calc import laws
    import sys
    allL = {**laws(), **new_laws()}
    if len(sys.argv) > 1:
        allL = {k: allL[k] for k in sys.argv[1].split(",")}
    for name, law in allL.items():
        psi, cov, _ = law.exact()
        mu, R, res = oracle_maxt(psi, cov, 2000)
        null = np.abs(psi) < 1e-12; off = ~np.eye(12, dtype=bool)
        nn = R[np.ix_(null, null)][~np.eye(null.sum(), dtype=bool)] if null.sum() > 1 else np.array([0])
        ns = R[np.ix_(null, ~null)].ravel() if (~null).any() else np.array([0])
        print(f"== {name}: mu {np.round(mu,2).tolist()}")
        print(f"   null-null rho [{nn.min():.2f},{nn.max():.2f}], null-signal rho [{ns.min():.2f},{ns.max():.2f}], prop q {np.round(propensity_quantiles(law),3).tolist()}")
        for a_, v in res.items():
            print(f"   alpha {a_}: maxT FWER {v['fwer']:.4f} FDR {v['fdr']:.4f} power {v['power']} | BH FDR {v['bh_fdr']:.4f} power {v['bh_power']}")
