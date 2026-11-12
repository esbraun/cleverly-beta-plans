"""Model-assisted Satterthwaite df: t-calibrated max-t band and pointwise. DIAGNOSTIC ONLY."""
import sys, numpy as np, pandas as pd
from scipy import stats
label, prefix = sys.argv[1], sys.argv[2]
co = pd.read_parquet(prefix + '.coords.parquet').merge(pd.read_parquet(prefix + '.df.parquet'), on=['replicate', 'name'])
rp = pd.read_parquet(prefix + '.reps.parquet').set_index('replicate')
names = list(co[co.replicate == 0].sort_values('j').name)
W = lambda col: co.pivot(index='replicate', columns='name', values=col)[names]
fpsi, fth, fse, psi, th, se, nu, kish = (W(c) for c in ('fpsi','ftruth','fse','psi','truth','se','nu_model','kish'))
R = len(fpsi); c0 = rp.c0.to_numpy()[:, None]; z = ((fpsi - fth).abs() / fse).to_numpy()
def cp(k): return stats.beta.ppf(0.005, k, R - k + 1), stats.beta.ppf(0.995, k + 1, R - k)
def show(tag, cov):
    k = int(np.sum(cov)); a, b = cp(k); print(f"  {tag:60s} {k/R:.4f} [{a:.4f}, {b:.4f}]")
print(f"== {label} model-assisted df (cells of the non-outcome columns: {int(co.ncell.max())})")
print('  nu_model median per coord:', nu.median().round(1).to_dict())
print('  nu_model min over coords and replicates:', round(float(nu.min().min()), 2), '; replicates with any nu<5:', round(float((nu < 5).any(axis=1).mean()), 4), '; any nu<10:', round(float((nu < 10).any(axis=1).mean()), 4))
print('  median nu_model / Kish:', round(float((nu / kish).median().median()), 2))
tail = 2 * stats.norm.sf(c0)
for tag, v in [('nu_model', nu), ('nu_model / 2', nu / 2), ('nu_model / 3', nu / 3)]:
    cj = stats.t.isf(tail / 2, v.to_numpy())
    show(f't-calibrated max-t band, df = {tag}', (z <= cj).all(1))
    print(f"     mean c_j/c {np.mean(cj / c0):.4f}")
pw = pd.DataFrame({'pw_id_z': ((psi - th).abs() / se <= 1.959964).mean(),
                   'pw_id_t(nu)': ((psi - th).abs().to_numpy() / se.to_numpy() <= stats.t.isf(0.025, nu.to_numpy())).mean(0),
                   'pw_logit_z': (z <= 1.959964).mean(0),
                   'pw_logit_t(nu)': (z <= stats.t.isf(0.025, nu.to_numpy())).mean(0)}, index=names)
print(pw.round(4).to_string())
