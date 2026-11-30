import numpy as np, pandas as pd
from scipy.stats import beta
t=pd.read_csv('/home/user/cleverly-beta-plans-x5r85/rows/X5/pilots/static-2/mediation_static_pilot_calibration_extended.csv')
t=t.sort_values('stage').groupby(['law','label']).tail(1)
R=8000; rng=np.random.default_rng(1); M=20000
def cp(k,n,a=0.01):
    lo=np.where(k>0,beta.ppf(a/2,k,n-k+1),0); hi=np.where(k<n,beta.ppf(1-a/2,k+1,n-k),1); return lo,hi
allok=np.ones(M,bool); out=[]
for _,r in t.iterrows():
    sd=np.sqrt(r.c/R)
    est=rng.normal(r.se_ratio,sd,M); hw=2.5758*sd
    k=rng.binomial(R,r.coverage,M); lo,hi=cp(k,R)
    cal=(est-hw>0.93)&(est+hw<1.07)&(lo>0.92)&(hi<0.98)
    cons=~cal&(est-hw>1)&(est-hw<=1.07)&(lo>=0.92)
    ok=cal|cons; allok&=ok
    out.append((r.law,r.label,round(r.se_ratio,4),round(r.coverage,4),round(cal.mean(),4),round(cons.mean(),4),round(1-ok.mean(),4)))
for o in out:
    if o[-1]>0.001 or o[-2]>0.001: print(o)
print('family no defect suspect (indep. rows):',allok.mean())
