"""The engine's IC at the truth on the quadrature: moments, tail shares, truncation, and the
pure-IC Wald interval (no nuisance estimation) sampled from the discretized IC distribution.

PYTHONPATH=<repo> python grid_ic.py LAW KM
"""
import sys, warnings
import numpy as np
from tests.studies import _mediation_static_law as law
from tests.studies import mediation_static as study
warnings.simplefilter("ignore")
name, km = sys.argv[1], int(sys.argv[2])
m = law.LAWS[name]
g = law.grid(m, km=km)
w = g["weight"].to_numpy(); w = w / w.sum()
res = law.fit(m, g, "truth", seed=0, population=True)
ic = res.influence_curves
blocks = law.block_names(); eff_names = law.effect_names(m)
labs = {"theta11": blocks[0], "theta10": blocks[1], "theta00": blocks[2], **{e: e for e in eff_names}}
# truncation: how much weight sits where an oracle g, h or r is below the bound
nu = res.nuisance.oof
for nm in ("g", "h", "r"):
    arr = getattr(nu, nm, None)
    if arr is None or np.ndim(arr) < 2: continue
    lo = (np.asarray(arr) < law.BOUND).any(axis=1) if np.ndim(arr) == 2 else None
    if lo is not None: print(f"{name} km={km} {nm}: weight with some arm below BOUND {w[lo].sum():.2e}; min {np.min(arr):.2e}")
psi = {k: res[v].psi for k, v in labs.items()}
tr = study.truths(name)
print(f"{name} km={km} rows={len(g)}")
for lab, eng in labs.items():
    d = ic[eng]
    m1 = np.sum(w * d); m2 = np.sum(w * d * d); m4 = np.sum(w * d ** 4)
    sd = np.sqrt(m2); key = f"{name}_{lab}"
    bound = study.EFFICIENCY_BOUNDS.get(key, np.nan)
    order = np.argsort(-d * d)  # largest D^2 first
    cw = np.cumsum(w[order]); cd = np.cumsum((w * d * d)[order]) / m2
    shares = []
    for n in (2000, 8000, 32000, 128000):
        k = np.searchsorted(cw, 1.0 / n)  # cells strictly inside the rarest 1/n of mass
        shares.append(cd[k - 1] if k > 0 else 0.0)
    print(f"  {lab:8s} psi-truth {psi[lab]-tr[lab]:+.1e} E[D] {m1:+.1e} sd {sd:.6f} (declared {bound:.6f}) "
          f"K {m4/m2**2:9.1f} top-1/n share " + " / ".join(f"{s:.3f}" for s in shares))
    if lab in ("theta10", "iie", "ide", "nie") and len(sys.argv) > 3:
        rng = np.random.default_rng(11)
        for n, R in ((2000, 20000), (8000, 8000), (32000, 3000)):
            means = np.empty(R); ses = np.empty(R)
            cdf = np.cumsum(w); cdf /= cdf[-1]
            for r in range(R):
                x = d[np.minimum(np.searchsorted(cdf, rng.random(n)), len(d) - 1)]
                means[r] = x.mean(); ses[r] = x.std(ddof=1) / np.sqrt(n)
            effsd = sd / np.sqrt(n)
            print(f"    pure-IC n={n} R={R}: SD/eff {means.std(ddof=1)/effsd:.3f} meanSE/eff {ses.mean()/effsd:.3f} "
                  f"rmsSE/eff {np.sqrt((ses**2).mean())/effsd:.3f} SEratio {ses.mean()/means.std(ddof=1):.3f} "
                  f"cov {np.mean(np.abs(means) <= 1.96*ses):.4f}")
