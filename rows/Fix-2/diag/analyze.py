import sys, numpy as np, pandas as pd
from scipy import stats
pd.set_option('display.width', 250); pd.set_option('display.max_rows', 200)
label, prefix = sys.argv[1], sys.argv[2]
co = pd.read_parquet(prefix + '.coords.parquet'); rp = pd.read_parquet(prefix + '.reps.parquet').set_index('replicate')
print(f"== {label}: replicates {len(rp)}, errors {rp.error.notna().sum()}, coords {co.name.nunique()}")
names = list(co[co.replicate == co.replicate.min()].sort_values('j').name)
W = lambda col: co.pivot(index='replicate', columns='name', values=col)[names]
fpsi, fth, fse, psi, th, se, kish = W('fpsi'), W('ftruth'), W('fse'), W('psi'), W('truth'), W('se'), W('kish')
skew, kurt = W('skew'), W('kurt')
scale = co.groupby('name').scale.first()[names]
R = len(fpsi); n = 2000
refused = fpsi.isna().any(axis=1)
print('refused (out of range) replicates:', int(refused.sum()))
c0, c1 = rp.c0, rp.c1
err = fpsi - fth
tstat = (err.abs() / fse).max(axis=1)
cov_pkg = (tstat <= c0) & ~refused
print(f"package coverage reproduced: {cov_pkg.mean():.4f}  (covered flag {rp.covered.astype(float).mean():.4f})")
# oracle pieces
sd = fpsi.std(ddof=1); mean = fpsi.mean()
corr = fpsi.corr().to_numpy()
ev, evec = np.linalg.eigh(corr); fac = evec * np.sqrt(np.clip(ev, 0, None))
rng = np.random.default_rng(20261112)
mx = np.concatenate([np.abs(rng.standard_normal((200000, len(names))) @ fac.T).max(1) for _ in range(10)])
c_or = float(np.quantile(mx, 0.95)); p0 = float((mx <= 1.959964).mean())
def cp(k, N):
    lo = stats.beta.ppf(0.005, k, N - k + 1) if k > 0 else 0.0
    hi = stats.beta.ppf(0.995, k + 1, N - k) if k < N else 1.0
    return lo, hi
def show(tag, cov):
    k = int(cov.sum()); lo, hi = cp(k, R)
    print(f"  {tag:62s} {k/R:.4f}  [{lo:.4f}, {hi:.4f}]")
print(f"oracle c (Gaussian at MC correlation of band-scale estimates) {c_or:.4f}; asymptotic pointwise joint coverage p0 {p0:.4f}")
print(f"package c: mean {c0.mean():.4f} sd {c0.std():.4f}; second seed mean {c1.mean():.4f}; MC sd at 10k = sd(c0-c1)/sqrt2 = {(c0-c1).std()/np.sqrt(2):.4f}")
print('-- decomposition (band scale)')
show('A oracle SD, oracle c, centred at MC mean (shape only)', ((fpsi - mean).abs() / sd).max(1) <= c_or)
show('B oracle SD, oracle c, centred at truth (+ bias)', (err.abs() / sd).max(1) <= c_or)
show('C reported SE, oracle c (+ studentization)', (tstat <= c_or) & ~refused)
show('D reported SE, package c 10k (shipped)', cov_pkg)
show('D2 reported SE, second-seed c 10k', (tstat <= c1) & ~refused)
show('D3 reported SE, mean of two 10k c (~20k draws)', (tstat <= (c0 + c1) / 2) & ~refused)
show('Bb oracle SD, package c', (err.abs() / sd).max(1) <= c0)
# SE inflation needed
for lam in (1.01, 1.02, 1.03, 1.05, 1.08):
    show(f'reported SE x {lam}, package c', (tstat / lam <= c0) & ~refused)
print('-- per coordinate (band scale unless noted)')
tab = pd.DataFrame({
    'scale': scale, 'truth': th.iloc[0], 'kish_med': kish.median(), 'kish_min': kish.min(),
    'bias/SD': (fpsi.mean() - fth.iloc[0]) / sd, 'MCSE': 1 / np.sqrt(R),
    'SEratio': fse.mean() / sd, 'SEratio_id': se.mean() / psi.std(ddof=1), 'cvSE': fse.std() / fse.mean(),
    'corr(SE,err)': [np.corrcoef(fse[c].dropna(), err[c].dropna())[0, 1] for c in names],
    'corr_id': [np.corrcoef(se[c], (psi - th)[c])[0, 1] for c in names],
    'pw_id': ((psi - th).abs() / se <= 1.959964).mean(), 'pw_band': (err.abs() / fse <= 1.959964).mean(),
    'up>c': (err / fse > c0.values[:, None]).mean(), 'lo<-c': (err / fse < -c0.values[:, None]).mean(),
    'skewIC': skew.median(), 'kurtIC': kurt.median(),
})
print(tab.round(4).to_string())
nominal_tail = (1 - stats.norm.cdf(c0.mean()))
print(f"nominal one-sided tail at mean c: {nominal_tail:.4f}")
# which coordinate attains the max on misses
miss = ~cov_pkg
arg = (err.abs() / fse).idxmax(axis=1)[miss]
print('argmax coordinate among misses:', arg.value_counts().to_dict())
co.attrs = {}
pd.to_pickle(dict(names=names, c_or=c_or, p0=p0, corr=corr), prefix + '.oracle.pkl')
