import pandas as pd, numpy as np
from scipy import stats
rng=np.random.default_rng(1)
d=pd.read_csv('/home/user/cleverly-tmle/tests/canonical/continuous_survival_variance/variance-rows.csv.gz')
d['S']=np.where(d.variance_rel_sd>0.125,np.maximum(d.ic_std_error,d.pv_std_error),d.ic_std_error)
z=stats.norm.ppf(.975); z99=stats.norm.ppf(.995)
def covers(y,s,t,lv,q):
    if not lv: return abs(y-t)<=q*s
    yy=np.clip(y,1e-6,1-1e-6); L=np.log(yy/(1-yy)); h=q*s/(yy*(1-yy)); Lt=np.log(t/(1-t))
    return abs(L-Lt)<=h
rows=[]
for (sc,est,fq),g in d.groupby(['scenario','estimand','first_quartile']):
    y=g.estimate.values; t=g.truth.iloc[0]; r=g.variance_rel_sd.values; lv=g.level.iloc[0]; n=len(y)
    qt=stats.t.ppf(0.975,np.maximum(2/np.maximum(r,1e-6)**2,5))
    idx=rng.integers(0,n,(300,n))
    rec=dict(sc=sc[:6],fq=fq,est=est.replace('cif_regimen','F').replace('ate_regimen[treated vs control','RD[')[:28])
    for nm,se,q in [('IC',g.ic_std_error.values,z),('S',g.S.values,z),('ICt',g.ic_std_error.values,qt),('St',g.S.values,qt)]:
        eff=se*q/z; c=covers(y,se,t,lv,q).astype(float)
        cv=c.mean(); cs=np.sqrt(cv*(1-cv)/n)
        ratio=eff.mean()/y.std(ddof=1)
        bs=eff[idx].mean(1)/y[idx].std(1,ddof=1); lo,hi=np.quantile(bs,[.005,.995])
        ok=(lo>=0.93)&(hi<=1.07)&(cv-z99*cs>=0.92)&(cv+z99*cs<=0.98)
        rec[nm+'_cov']=cv; rec[nm+'_rat']=ratio; rec[nm+'_ok']=ok
    rows.append(rec)
o=pd.DataFrame(rows); pd.set_option('display.width',260)
print(o.round(3).to_string())
for fq in [True,False]:
    s=o[o.fq==fq]; print('first_quartile' if fq else 'later', {k:int(s[k].sum()) for k in s if k.endswith('_ok')}, 'of',len(s))
    s2=s[s.sc!='v2_hea']; print('  excl v2', {k:int(s2[k].sum()) for k in s2 if k.endswith('_ok')}, 'of',len(s2))
o.to_csv('explore5.csv',index=False)
