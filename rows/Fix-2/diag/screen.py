"""Post hoc screening of candidate corrections on the refitted replicates. DIAGNOSTIC ONLY."""
import sys, numpy as np, pandas as pd
from scipy import stats
label, prefix = sys.argv[1], sys.argv[2]
co = pd.read_parquet(prefix + '.coords.parquet'); rp = pd.read_parquet(prefix + '.reps.parquet').set_index('replicate')
names = list(co[co.replicate == co.replicate.min()].sort_values('j').name)
W = lambda col: co.pivot(index='replicate', columns='name', values=col)[names]
fpsi, fth, fse, psi, th, se, kish, kurt = (W(c) for c in ('fpsi','ftruth','fse','psi','truth','se','kish','kurt'))
scale = co.groupby('name').scale.first()[names]; lo = co.groupby('name').lo.first()[names]
R = len(fpsi); n = 2000; c0 = rp.c0.to_numpy()[:, None]
refused = fpsi.isna().any(axis=1).to_numpy()
z = (fpsi - fth).abs() / fse
def cp(k):
    return (stats.beta.ppf(0.005, k, R - k + 1), stats.beta.ppf(0.995, k + 1, R - k))
def show(tag, cov):
    cov = np.asarray(cov) & ~refused; k = int(cov.sum()); a, b = cp(k)
    print(f"  {tag:66s} {k/R:.4f} [{a:.4f}, {b:.4f}]")
print(f"== {label} (DIAGNOSTIC, post hoc on the committed seeds; not a verdict)")
show('shipped: logit band, package c', (z.to_numpy() <= c0).all(1))
tail = 2 * stats.norm.sf(c0)
for tag, nu in [('Kish - 1', kish - 1), ('Satterthwaite 2n/(kappa-1)', 2 * n / (kurt - 1))]:
    cj = stats.t.isf(tail / 2, nu.to_numpy())
    show(f't-calibrated max-t, per-coordinate df = {tag}', (z.to_numpy() <= cj).all(1))
    print(f"     mean c_j/c over coords: {np.nanmean(cj / c0):.4f}; median df {np.nanmedian(nu):.1f}, min df {np.nanmin(nu):.1f}")
# arcsine-sqrt for level means (bounds 0,1), keep others
za = z.copy()
for nm in names:
    if scale[nm] == 'range_logit' and lo[nm] == 0.0:
        p = psi[nm].clip(1e-12, 1 - 1e-12); t0 = th[nm]
        za[nm] = (np.arcsin(np.sqrt(p)) - np.arcsin(np.sqrt(t0))).abs() / (se[nm] / (2 * np.sqrt(p * (1 - p))))
show('arcsine-sqrt band for the means, package c', (za.to_numpy() <= c0).all(1))
# identity band for reference
zi = (psi - th).abs() / se
for nm in names:
    if scale[nm] == 'log': zi[nm] = z[nm]
show('identity band (old scale) for bounded estimates, package c', (zi.to_numpy() <= c0).all(1))
# pointwise per coordinate: identity Wald, logit Wald, t(Kish-1) on logit
pw = pd.DataFrame({
    'pw_identity_1.96': ((psi - th).abs() / se <= 1.959964).mean(),
    'pw_logit_1.96': (z <= 1.959964).mean(),
    'pw_logit_t(kish-1)': (z.to_numpy() <= stats.t.isf(0.025, (kish - 1).to_numpy())).mean(0),
    'pw_logit_t(satt)': (z.to_numpy() <= stats.t.isf(0.025, (2 * n / (kurt - 1)).to_numpy())).mean(0),
}, index=names)
print(pw.round(4).to_string())
