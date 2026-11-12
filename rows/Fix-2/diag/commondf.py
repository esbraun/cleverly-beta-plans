"""Common-df multivariate-t arms against the per-coordinate marginal-t mapping. DIAGNOSTIC ONLY.

Arms (all on the shipped range-logit band, package critical value c0 per replicate):
  per-coord : c_j = t.isf(norm.sf(c0), max(Kish_j, 5))                 (declared rule)
  min-copula: c_j = t.isf(norm.sf(c0), max(min_j Kish_j, 5)) for all j (common df, Gaussian copula)
  min-mvt   : c   = c0 * q(nu)/q(inf), nu = max(min_j Kish_j, 5), q the 0.95 quantile of
              max|Z|/sqrt(chi2_nu/nu) with Z ~ N(0, oracle corr)       (exact multivariate t, shared denominator)
"""
import sys, pickle, numpy as np, pandas as pd
from scipy import stats
prefix = sys.argv[1]
co = pd.read_parquet(prefix + '.coords.parquet'); rp = pd.read_parquet(prefix + '.reps.parquet').set_index('replicate')
names = list(co[co.replicate == co.replicate.min()].sort_values('j').name)
W = lambda col: co.pivot(index='replicate', columns='name', values=col)[names]
fpsi, fth, fse, kish = (W(c) for c in ('fpsi', 'ftruth', 'fse', 'kish'))
R = len(fpsi); c0 = rp.c0.to_numpy()[:, None]
refused = fpsi.isna().any(axis=1).to_numpy()
z = ((fpsi - fth).abs() / fse).to_numpy(); K = kish.to_numpy()
orc = pickle.load(open(prefix + '.oracle.pkl', 'rb'))
idx = [list(orc['names']).index(nm) for nm in names]
C = np.asarray(orc['corr'])[np.ix_(idx, idx)]
rng = np.random.default_rng(20261112)
L = np.linalg.cholesky(C + 1e-10 * np.eye(len(C)))
M = np.abs(rng.standard_normal((400_000, len(C))) @ L.T).max(1)
q_inf = np.quantile(M, 0.95)
S2 = rng.standard_normal(400_000)  # reused uniform stream for chi2 via ppf
U = rng.uniform(size=400_000)
def q_nu(nu):
    if not np.isfinite(nu): return q_inf
    s = np.sqrt(stats.chi2.ppf(U, nu) / nu)
    return np.quantile(M / s, 0.95)
grid = np.unique(np.r_[np.arange(5, 30, 0.5), np.arange(30, 200, 5), np.arange(200, 2001, 50)])
qg = np.array([q_nu(g) for g in grid])
def q_interp(nu):
    nu = np.minimum(nu, grid[-1]); return np.interp(nu, grid, qg)
def cover(cj):
    cov = (z <= cj).all(1) & ~refused; return cov.mean()
tail = stats.norm.sf(c0)
nu_pc = np.maximum(K, 5.0)
c_pc = np.where(np.isinf(nu_pc), c0, stats.t.isf(tail, nu_pc))
numin = np.maximum(np.nanmin(K, axis=1), 5.0)[:, None]
c_mc = np.broadcast_to(np.where(np.isinf(numin), c0, stats.t.isf(tail, numin)), z.shape)
c_mvt = np.broadcast_to(c0 * q_interp(numin) / q_inf, z.shape)
print(f'{prefix}: R {R}, k {len(names)}, oracle-corr q_inf {q_inf:.3f}; median min_j Kish {np.nanmedian(np.nanmin(K,1)):.1f}, share min_j Kish < 5 {(np.nanmin(K,1)<5).mean():.3f}')
for tag, cj in [('normal (shipped)', np.broadcast_to(c0, z.shape)), ('per-coordinate t, max(Kish_j,5)', c_pc),
                ('common df min-copula', c_mc), ('common df exact mvt (oracle corr)', c_mvt)]:
    k = int(((z <= cj).all(1) & ~refused).sum())
    lo, hi = stats.beta.ppf(0.005, k, R - k + 1), stats.beta.ppf(0.995, k + 1, R - k)
    print(f'  {tag:38s} {k/R:.4f} [{lo:.4f}, {hi:.4f}]  mean c_j/c0 {np.mean(cj/c0):.4f}  median max_j c_j/c0 {np.median((cj/c0).max(1)):.4f}')
