import pandas as pd, numpy as np
from scipy import stats
d=pd.read_csv('/home/user/cleverly-tmle/tests/canonical/continuous_survival_variance/variance-rows.csv.gz')
d=d[d.first_quartile]
d['S']=np.where(d.variance_rel_sd>0.125,np.maximum(d.ic_std_error,d.pv_std_error),d.ic_std_error)
print('std_error==ic', np.allclose(d.std_error,d.ic_std_error), 'std_error==S',np.allclose(d.std_error,d.S))
z=1.959964
def cov(y,s,t,tr):
    if tr=='id': return np.mean(abs(y-t)<=z*s)
    yy=np.clip(y,1e-6,1-1e-6)
    if tr=='logit': return np.mean(abs(np.log(yy/(1-yy))-np.log(t/(1-t)))<=z*s/(yy*(1-yy)))
    if tr=='sqrt': return np.mean(abs(np.sqrt(yy)-np.sqrt(t))<=z*s/(2*np.sqrt(yy)))
rows=[]
for (sc,est),g in d.groupby(['scenario','estimand']):
    y=g.estimate.values; t=g.truth.iloc[0]
    r=dict(sc=sc[:6],est=est.replace('cif_regimen','F').replace('ate_regimen[treated vs control','RD[')[:28])
    for nm,s in [('S',g.S.values),('ic',g.ic_std_error.values),('pv',g.pv_std_error.values),('or',g.oracle_std_error.values)]:
        r['id_'+nm]=cov(y,s,t,'id')
        if g.level.iloc[0]:
            r['lg_'+nm]=cov(y,s,t,'logit'); r['sq_'+nm]=cov(y,s,t,'sqrt')
    rows.append(r)
pd.set_option('display.width',250)
print(pd.DataFrame(rows).round(3).to_string())
