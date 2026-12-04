import pandas as pd, numpy as np
from scipy import stats
d=pd.read_csv('/home/user/cleverly-tmle/tests/canonical/continuous_survival_variance/variance-rows.csv.gz')
d['S']=np.where(d.variance_rel_sd>0.125,np.maximum(d.ic_std_error,d.pv_std_error),d.ic_std_error)
z=stats.norm.ppf(.975)
g0=d[d.first_quartile & d.estimand.str.contains('cif_regimen') & d.estimand.str.contains('treated, cause2')]
def w(y,s,q):
    L=np.log(y/(1-y)); h=q*s/(y*(1-y)); return (1/(1+np.exp(-(L+h)))-1/(1+np.exp(-(L-h))))
for sc,g in g0.groupby('scenario'):
    y=g.estimate.values; s=g.S.values; r=g.variance_rel_sd.values
    q5=stats.t.ppf(.975,np.maximum(2/r**2,5)); q0=stats.t.ppf(.975,2/r**2)
    print(sc[:6],'mean width ratio floored %.3f unfloored %.3f ; mean q/z-1 floored %.3f'%(w(y,s,q5).mean()/w(y,s,z).mean(),w(y,s,q0).mean()/w(y,s,z).mean(),q5.mean()/z-1))
