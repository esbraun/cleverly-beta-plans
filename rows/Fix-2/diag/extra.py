import sys, numpy as np, pandas as pd
from scipy import stats
label, prefix = sys.argv[1], sys.argv[2]
co = pd.read_parquet(prefix + '.coords.parquet'); rp = pd.read_parquet(prefix + '.reps.parquet').set_index('replicate')
o = pd.read_pickle(prefix + '.oracle.pkl'); names = o['names']; c_or = o['c_or']
W = lambda col: co.pivot(index='replicate', columns='name', values=col)[names]
fpsi, fth, fse, kish = W('fpsi'), W('ftruth'), W('fse'), W('kish'); err = fpsi - fth
c0 = rp.c0.to_numpy()[:, None]; z = (err.abs() / fse).to_numpy()
q = fpsi.quantile([0.25, 0.75]); rsd = (q.loc[0.75] - q.loc[0.25]) / 1.349
rsd_c = (fpsi - fpsi.median()).abs().median() * 1.4826
print(label)
print('  oracle with robust SD (IQR/1.349), oracle c:', round(float(((err.abs() / rsd).max(axis=1) <= c_or).mean()), 4))
print('  robust SD / MC SD range:', round(float((rsd / fpsi.std()).min()), 3), round(float((rsd / fpsi.std()).max()), 3))
print('  SE / robust SD mean:', round(float((fse.mean() / rsd).mean()), 4))
pt = (z > c0).mean(0); nom = 2 * stats.norm.sf(c0.mean())
print(f'  sum over coords of two-sided tail beyond package c: {pt.sum():.4f} vs nominal sum {nom*len(names):.4f} (k={len(names)})')
worst = pd.Series(pt, index=names).sort_values(ascending=False).head(6)
print('  worst coords tail:', worst.round(4).to_dict(), 'nominal', round(nom, 4))
# drop each coordinate in turn
base = (z <= c0).all(1).mean()
gains = {nm: (np.delete(z, j, 1) <= c0).all(1).mean() - base for j, nm in enumerate(names)}
print('  coverage gain from dropping one coordinate (top 5):', {k: round(v, 4) for k, v in sorted(gains.items(), key=lambda kv: -kv[1])[:5]})
for thr in (5, 10):
    print(f'  replicates with any Kish-1 < {thr}:', round(float(((kish - 1) < thr).any(axis=1).mean()), 4))
