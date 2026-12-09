import pandas as pd, numpy as np, sys
sys.path.insert(0,'/home/user/cleverly-beta-plans/rows/X164/probes')
import _law5
tr=_law5.truth()
d=pd.concat([pd.read_csv(f'/tmp/x164/a1pilot/fits-n{n}-291000-291199.csv') for n in (2000,32000)])
h=d[d.horizon==5].copy(); h['truth']=h.estimand.map(tr); h['cov']=(h.lo<=h.truth)&(h.truth<=h.hi)
h['N']=h['n']
def f(x):
    n=x.name[0]
    return pd.Series(dict(R=len(x),cov=x['cov'].mean(),ratio=x.se.mean()/x.psi.std(),
 rn_sd=np.sqrt(n)*x.psi.std(), rn_se=np.sqrt(n)*x.se.mean(), cvse=x.se.std()/x.se.mean(),
 b_sd=(x.psi-x.truth).mean()/x.psi.std(), kurt=x.psi.kurt(), skew=x.psi.skew(), warned=x.warned.mean(),
 cov_unw=x['cov'][~x.warned].mean() if (~x.warned).any() else np.nan, n_unw=(~x.warned).sum(),
 kish=x.kish.median(), relsd=x.variance_rel_sd.median(), over=x.over_threshold.mean(),
 corr_se_err=np.corrcoef(x.se, np.abs(x.psi-x.truth))[0,1]))
o=h.groupby(['N','arm','est','estimand']).apply(f)
pd.set_option('display.width',250); print(o.round(3).to_string())
