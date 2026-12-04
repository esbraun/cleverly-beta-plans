import pandas as pd, numpy as np
from scipy import stats
d=pd.read_csv('/home/user/cleverly-tmle/tests/canonical/continuous_survival_variance/variance-rows.csv.gz')
d['S']=np.where(d.variance_rel_sd>0.125,np.maximum(d.ic_std_error,d.pv_std_error),d.ic_std_error)
z=stats.norm.ppf(.975)
g0=d[d.first_quartile & d.estimand.str.contains('cif_regimen') & d.estimand.str.contains('treated, cause2')]
for sc,g in g0.groupby('scenario'):
    y=g.estimate.values; t=g.truth.iloc[0]; s=g.S.values; sd=y.std(ddof=1); r=g.variance_rel_sd.values
    nu=np.maximum(2/r**2,5); qt=stats.t.ppf(.975,nu)
    L=np.log(y/(1-y)); Lt=np.log(t/(1-t))
    idt=(abs(y-t)<=z*sd).mean(); ids=(abs(y-t)<=z*s).mean()
    lo=(y+z*s<t).mean(); hi=(y-z*s>t).mean()
    lg=(abs(L-Lt)<=z*s/(y*(1-y))).mean(); lgt=(abs(L-Lt)<=z*sd/(y*(1-y))).mean()
    cor=np.corrcoef(y,s)[0,1]
    # one-sided misses under t and const
    qc=qt.mean(); h=lambda q: q*s/(y*(1-y))
    tl=(L+h(qt)<Lt).mean(); th=(L-h(qt)>Lt).mean(); cl=(L+h(qc)<Lt).mean(); ch=(L-h(qc)>Lt).mean()
    print(sc[:6], 'n',len(y),'idTrueSD %.3f idS %.3f miss lo %.3f hi %.3f cor %.2f logitS %.3f logitTrueSD %.3f medr %.2f | t miss lo/hi %.3f/%.3f const %.3f/%.3f'%(idt,ids,lo,hi,cor,lg,lgt,np.median(r),tl,th,cl,ch))
