import pandas as pd, numpy as np
from scipy import stats
d=pd.read_csv('/home/user/cleverly-tmle/tests/canonical/continuous_survival_variance/variance-rows.csv.gz')
d['S']=np.where(d.variance_rel_sd>0.125,np.maximum(d.ic_std_error,d.pv_std_error),d.ic_std_error)
z=1.959964
def cov(y,s,t,tr,q):
    if tr=='id': return np.mean(abs(y-t)<=q*s), np.mean(2*q*s)
    yy=np.clip(y,1e-6,1-1e-6); 
    lo=1/(1+np.exp(-(np.log(yy/(1-yy))-q*s/(yy*(1-yy))))); hi=1/(1+np.exp(-(np.log(yy/(1-yy))+q*s/(yy*(1-yy)))))
    return np.mean((lo<=t)&(t<=hi)), np.mean(hi-lo)
rows=[]
for (sc,est,fq),g in d.groupby(['scenario','estimand','first_quartile']):
    y=g.estimate.values; t=g.truth.iloc[0]; s=g.S.values; r=g.variance_rel_sd.values
    df=np.maximum(2/np.maximum(r,1e-6)**2,5); qt=stats.t.ppf(0.975,df)
    lv=g.level.iloc[0]; tr='logit' if lv else 'id'
    c0,w0=cov(y,s,t,tr,z); c1,w1=cov(y,s,t,tr,qt)
    rows.append(dict(sc=sc[:6],fq=fq,est=est.replace('cif_regimen','F').replace('ate_regimen[treated vs control','RD[')[:28],
       med_r=np.median(r),med_df=np.median(df),shipped=c0,t_df=c1,width=w1/w0))
o=pd.DataFrame(rows).round(3); pd.set_option('display.width',250); print(o.to_string())
