import sys, warnings, numpy as np, pandas as pd
from joblib import Parallel, delayed
def one(seed):
    warnings.filterwarnings('ignore')
    from tests.studies import stratified_alternating_law as law
    from tests.studies.stratified_incremental_msm_properties import fit_msm
    f = law.sample(2000, seed); r = fit_msm(f); tr = law.truths('logit')
    e = r['msm[a][V=2]']; d = np.asarray(e.influence_curve, float); rows = d != 0
    u = d[rows] - d[rows].mean(); m = int(rows.sum()); kap = m*np.sum(u**4)/np.sum(u**2)**2
    ua = d - d.mean(); n=len(d); kapa = n*np.sum(ua**4)/np.sum(ua**2)**2
    return dict(seed=seed, est=e.psi, se=e.std_error, truth=tr['msm[a][V=2]'], m=m, n=n,
                nu_carry=2*m/(kap-1), nu_all=2*n/(kapa-1), status=str(e.inference))
R=int(sys.argv[1])
res = Parallel(n_jobs=2)(delayed(one)(990000+s) for s in range(R))
d = pd.DataFrame(res); d.to_parquet(sys.argv[2])
from scipy import stats
z=stats.norm.ppf(.975); zz=np.abs(d.est-d.truth)/d.se
print("R", len(d), "carrying rows m: median", d.m.median(), "n", d.n.iloc[0], "statuses", d.status.unique())
print("median nu carry %.1f all %.1f"%(d.nu_carry.median(), d.nu_all.median()))
for nm in ("nu_carry","nu_all"):
    tc=stats.t.ppf(.975,np.maximum(d[nm],5)); print(nm, "capped-t coverage %.4f"%(zz<=tc).mean())
print("normal %.4f"%(zz<=z).mean(), "SE ratio %.3f"%(d.se.mean()/d.est.std(ddof=1)), "robust ratio %.3f"%(d.se.mean()/(stats.iqr(d.est)/1.349)),
      "excess kurt %.1f"%stats.kurtosis(d.est))
