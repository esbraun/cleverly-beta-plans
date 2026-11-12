"""How often a Fix-3 withheld member (moment df < 5) would touch a band fit. DIAGNOSTIC ONLY."""
import sys, numpy as np, pandas as pd
from scipy import stats
prefix = sys.argv[1]; n = int(sys.argv[2])
co = pd.read_parquet(prefix + '.coords.parquet'); rp = pd.read_parquet(prefix + '.reps.parquet').set_index('replicate')
names = list(co[co.replicate == co.replicate.min()].sort_values('j').name)
W = lambda col: co.pivot(index='replicate', columns='name', values=col)[names]
fpsi, fth, fse, kish = (W(c) for c in ('fpsi','ftruth','fse','kish'))
R = len(fpsi); c0 = rp.c0.to_numpy()[:, None]
refused = fpsi.isna().any(axis=1).to_numpy()
z = ((fpsi - fth).abs() / fse).to_numpy()
K = kish.to_numpy()
nu_n = 2 * K / (1 - K / n)          # moment df over all n rows: a lower bound on Fix-3's df over carrying rows
nu5 = np.maximum(K, 5.0)
cj = np.where(np.isinf(nu5), c0, stats.t.isf(stats.norm.sf(c0), nu5))
cov_t = (z <= cj).all(1) & ~refused
w = (nu_n < 5).any(1)
print(prefix, 'R', R, 'k', len(names))
print(f'  fits with any member moment df(n rows) < 5 (upper bound on Fix-3 withholding): {w.mean():.4f} ({w.sum()})')
print(f'  t band max(Kish,5), all fits: {cov_t.mean():.4f}')
print(f'  t band, those fits: {cov_t[w].mean() if w.any() else float("nan"):.4f}')
print(f'  t band, withheld fits counted not covered: {(cov_t & ~w).mean():.4f}')
print(f'  t band, withheld fits dropped from the denominator: {cov_t[~w].mean():.4f}')
