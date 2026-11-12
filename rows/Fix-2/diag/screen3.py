"""Feasible-Welch df (= Kish count) t-calibration, band and pointwise, plus df floors. DIAGNOSTIC."""
import sys, numpy as np, pandas as pd
from scipy import stats
label, prefix = sys.argv[1], sys.argv[2]
co = pd.read_parquet(prefix + '.coords.parquet'); rp = pd.read_parquet(prefix + '.reps.parquet').set_index('replicate')
names = list(co[co.replicate == 0].sort_values('j').name)
W = lambda col: co.pivot(index='replicate', columns='name', values=col)[names]
fpsi, fth, fse, psi, th, se, kish = (W(c) for c in ('fpsi','ftruth','fse','psi','truth','se','kish'))
R = len(fpsi); c0 = rp.c0.to_numpy()[:, None]; z = ((fpsi - fth).abs() / fse).to_numpy()
zi = ((psi - th).abs() / se).to_numpy()
def cp(k): return stats.beta.ppf(0.005, k, R - k + 1), stats.beta.ppf(0.995, k + 1, R - k)
def show(tag, cov):
    k = int(np.sum(cov)); a, b = cp(k); print(f"  {tag:62s} {k/R:.4f} [{a:.4f}, {b:.4f}]")
tail = 2 * stats.norm.sf(c0)
print(f'== {label}')
for floor in (None, 5.0):
    nu = kish.to_numpy() if floor is None else np.maximum(kish.to_numpy(), floor)
    cj = stats.t.isf(tail / 2, nu)
    show(f'band, t-calibrated, df = Kish' + ('' if floor is None else f' floored at {floor:g}'), (z <= cj).all(1))
cj = stats.t.isf(tail / 2, kish.to_numpy())
# band on the identity scale with the same t-calibration (is the logit still needed?)
show('band, identity scale, t-calibrated df = Kish', (zi <= cj).all(1))
print('  pointwise, df = Kish:')
pw = pd.DataFrame({'id_z': (zi <= 1.96).mean(0), 'id_t': (zi <= stats.t.isf(0.025, kish.to_numpy())).mean(0),
                   'logit_z': (z <= 1.96).mean(0), 'logit_t': (z <= stats.t.isf(0.025, kish.to_numpy())).mean(0),
                   'kish_med': kish.median().to_numpy()}, index=names)
print(pw.round(4).to_string())
