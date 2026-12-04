import pandas as pd, numpy as np
from scipy import stats
d=pd.read_csv('/home/user/cleverly-tmle/tests/canonical/continuous_survival_variance/variance-rows.csv.gz')
d['S']=np.where(d.variance_rel_sd>0.125,np.maximum(d.ic_std_error,d.pv_std_error),d.ic_std_error)
z=stats.norm.ppf(.975); z99=stats.norm.ppf(.995)
d['qt']=stats.t.ppf(.975,np.maximum(2/d.variance_rel_sd**2,5))
dd=d[d.scenario!='v2_heavy_weights'] if 'v2_heavy_weights' in d.scenario.unique() else d[~d.scenario.str.startswith('v2')]
c=dd.qt.mean()  # single global multiplier, same mean critical value over all non-V2 fits
print('global const q', round(c,4), 'widening', round(c/z-1,4))
def covers(y,s,t,lv,q):
    if not lv: return abs(y-t)<=q*s
    yy=np.clip(y,1e-6,1-1e-6); L=np.log(yy/(1-yy)); h=q*s/(yy*(1-yy)); Lt=np.log(t/(1-t))
    return abs(L-Lt)<=h
def ok(cv,n): cs=np.sqrt(cv*(1-cv)/n); return (cv-z99*cs>=0.92)&(cv+z99*cs<=0.98)
res=[]
for (sc,est,fq),g in dd.groupby(['scenario','estimand','first_quartile']):
    y=g.estimate.values; t=g.truth.iloc[0]; lv=g.level.iloc[0]; s=g.S.values; n=len(y)
    a=covers(y,s,t,lv,g.qt.values).mean(); b=covers(y,s,t,lv,c).mean(); s0=covers(y,s,t,lv,z).mean()
    res.append(dict(sc=sc,est=est,fq=fq,S=s0,St=a,Sglob=b,okt=ok(a,n),okg=ok(b,n),ok0=ok(s0,n),devt=abs(a-.95),devg=abs(b-.95),dev0=abs(s0-.95)))
r=pd.DataFrame(res)
for fq in [True,False]:
    q=r[r.fq==fq]; print('fq' if fq else 'later', 'cov-clause pass: shipped',q.ok0.sum(),'t',q.okt.sum(),'global-const',q.okg.sum(),'of',len(q),
      '| mean|cov-.95|: shipped %.4f t %.4f global %.4f'%(q.dev0.mean(),q.devt.mean(),q.devg.mean()))
tc=r[r.fq & r.est.str.contains('treated, cause2') & r.est.str.startswith('cif')]
print(tc[['sc','S','St','Sglob']].round(3).to_string())
# a plain 10% widening
