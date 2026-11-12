import sys, numpy as np, pandas as pd
from scipy import stats
label, prefix = sys.argv[1], sys.argv[2]
co = pd.read_parquet(prefix + '.coords.parquet'); rp = pd.read_parquet(prefix + '.reps.parquet').set_index('replicate')
o = pd.read_pickle(prefix + '.oracle.pkl'); names = o['names']; c_or = o['c_or']
W = lambda col: co.pivot(index='replicate', columns='name', values=col)[names]
fpsi, fth, fse = W('fpsi'), W('ftruth'), W('fse'); err = fpsi - fth; R = len(fpsi)
sd = fpsi.std(ddof=1); lvl = fse.mean() / sd
c0 = rp.c0.to_numpy()[:, None]
f = lambda m: f"{m.mean():.4f}"
print(label, 'mean SE ratio', round(float(lvl.mean()), 4), 'range', round(float(lvl.min()), 4), round(float(lvl.max()), 4))
print('  B  oracle SD, oracle c                     ', f(((err.abs() / sd).max(axis=1) <= c_or)))
print('  C1 reported SE rescaled to unit mean ratio ', f(((err.abs() / (fse / lvl)).max(axis=1) <= c_or)), '(variability + coupling only)')
print('  C  reported SE, oracle c                   ', f(((err.abs() / fse).max(axis=1) <= c_or)))
# coupling-free: SE with its own variability but independent of the error (permute SE across replicates)
rng = np.random.default_rng(1); perm = fse.to_numpy()[rng.permutation(R)]
print('  C2 reported SE, shuffled across replicates ', f(((err.abs().to_numpy() / perm).max(axis=1) <= c_or)), '(level + variability, no coupling)')
# whole-SE inflation that would reach 0.95 at package c
for lam in np.arange(1.00, 1.12, 0.005):
    if (((err.abs() / fse).to_numpy() / lam).max(axis=1) <= c0[:, 0]).mean() >= 0.95:
        print('  smallest uniform SE inflation reaching 0.95 at package c:', round(lam, 3)); break
