import pandas as pd, numpy as np
from scipy import stats
d=pd.read_csv('/home/user/cleverly-tmle/tests/canonical/continuous_survival_variance/variance-rows.csv.gz')
d['S']=np.where(d.variance_rel_sd>0.125,np.maximum(d.ic_std_error,d.pv_std_error),d.ic_std_error)
d=d[d.scenario!='v2_heavy_weights']
z=stats.norm.ppf(.975)
def cov(g,q):
    y=g.estimate.values;t=g.truth.iloc[0];s=g.S.values
    if g.level.iloc[0]:
        yy=np.clip(y,1e-6,1-1e-6);return np.mean(abs(np.log(yy/(1-yy))-np.log(t/(1-t)))<=q*s/(yy*(1-yy)))
    return np.mean(abs(y-t)<=q*s)
G=list(d.groupby(['scenario','estimand','first_quartile']))
def summary(qfun,name):
    c=[];w=[];fq=[]
    for k,g in G:
        q=qfun(g); c.append(cov(g,q)); w.append(np.mean(q)/z); fq.append(k[2])
    c=np.array(c);w=np.array(w);fq=np.array(fq)
    print(f"{name:12s} FQ cov min {c[fq].min():.3f} mean|c-.95| {np.mean(abs(c[fq]-.95)):.4f} width {w[fq].mean():.3f} | later cov min {c[~fq].min():.3f} mean|c-.95| {np.mean(abs(c[~fq]-.95)):.4f} width {w[~fq].mean():.3f}")
summary(lambda g: z,'normal')
summary(lambda g: stats.t.ppf(.975,np.maximum(2/np.maximum(g.variance_rel_sd.values,1e-6)**2,5)),'t(nu)')
for f in [1.038,1.06,1.10,1.15]:
    summary(lambda g,f=f: z*f,f'global {f}')
