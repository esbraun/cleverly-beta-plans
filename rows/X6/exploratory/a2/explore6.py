import pandas as pd, numpy as np
from scipy import stats
d=pd.read_csv('/home/user/cleverly-tmle/tests/canonical/continuous_survival_variance/variance-rows.csv.gz')
d['S']=np.where(d.variance_rel_sd>0.125,np.maximum(d.ic_std_error,d.pv_std_error),d.ic_std_error)
d=d[d.level]
rows=[]
for (sc,est,fq),g in d.groupby(['scenario','estimand','first_quartile']):
    y=g.estimate.values; t=g.truth.iloc[0]; s=g.S.values; r=g.variance_rel_sd.values
    q=stats.t.ppf(.975,np.maximum(2/np.maximum(r,1e-6)**2,5))
    yy=np.clip(y,1e-6,1-1e-6); L=np.log(yy/(1-yy)); Lt=np.log(t/(1-t)); sl=s/(yy*(1-yy))
    rows.append(dict(sc=sc[:6],fq=fq,est=est[12:40],id_t=np.mean(abs(y-t)<=q*s),lg_t=np.mean(abs(L-Lt)<=q*sl),
      id_t_lo=np.mean(y-q*s>t),id_t_hi=np.mean(y+q*s<t)))
o=pd.DataFrame(rows).round(3); print(o[o.fq].to_string())
