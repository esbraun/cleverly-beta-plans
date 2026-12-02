import pandas as pd, numpy as np
from scipy import stats
d=pd.read_csv('/home/user/cleverly-tmle/tests/canonical/continuous_survival_variance/variance-rows.csv.gz')
d['S']=np.where(d.variance_rel_sd>0.125,np.maximum(d.ic_std_error,d.pv_std_error),d.ic_std_error)
z=stats.norm.ppf(.975)
print('fits with 2/r^2<5: all', round((2/d.variance_rel_sd**2<5).mean(),5), 'fq', round((2/d[d.first_quartile].variance_rel_sd**2<5).mean(),5))
def covers(y,s,t,lv,q):
    if not lv: return abs(y-t)<=q*s
    yy=np.clip(y,1e-6,1-1e-6); L=np.log(yy/(1-yy)); h=q*s/(yy*(1-yy)); Lt=np.log(t/(1-t))
    return abs(L-Lt)<=h
rows=[]
for (sc,est,fq),g in d.groupby(['scenario','estimand','first_quartile']):
    y=g.estimate.values; t=g.truth.iloc[0]; r=g.variance_rel_sd.values; lv=g.level.iloc[0]; s=g.S.values
    nu=2/np.maximum(r,1e-6)**2; nu5=np.maximum(nu,5)
    qt=stats.t.ppf(.975,nu); qt5=stats.t.ppf(.975,nu5)
    qc=qt5.mean()  # constant inflation with the same mean critical value
    switched=(r>0.125)&(g.pv_std_error.values>g.ic_std_error.values)
    rows.append(dict(sc=sc[:6],fq=fq,est=est.replace('cif_regimen','F').replace('ate_regimen[treated vs control','RD[')[:28],
      S=covers(y,s,t,lv,z).mean(), St=covers(y,s,t,lv,qt).mean(), St5=covers(y,s,t,lv,qt5).mean(),
      Sconst=covers(y,s,t,lv,qc).mean(), widen_mean=qt5.mean()/z-1, widen_med=np.median(qt5)/z-1,
      pv_share=switched.mean(), med_nu=np.median(nu)))
o=pd.DataFrame(rows); pd.set_option('display.width',250)
f=o[o.fq].copy(); print(f.round(3).to_string())
l=o[~o.fq]; print('later widen_mean range',l.widen_mean.min().round(3),l.widen_mean.max().round(3), 'median nu later min',l.med_nu.min().round(1))
print('fq widen_mean range',f.widen_mean.min().round(3),f.widen_mean.max().round(3))
o.to_csv('check1.csv',index=False)
