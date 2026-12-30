"""Chance of the hazard study's first-row gates, resampling the committed whole fits (their estimates and SEs are the ones today's code gives)."""
import numpy as np,pandas as pd
from scipy.stats import beta,t,norm
from tests.studies.evidence import properties as pr
rng=np.random.default_rng(334195); R=2000
def floor(k,n,f): return beta.ppf(.005,k,n-k+1)>=f
def ceil(k,n,f): 
    u=np.where(k<n,beta.ppf(.995,np.minimum(k+1,n),np.maximum(n-k,1)),1); return u<=f
P=pd.read_parquet('tests/canonical/hazard_time_varying_multinode/replicates.parquet').reset_index(drop=True); P=P[P.implementation=='cleverly']
C=pd.read_parquet('tests/canonical/hazard_time_varying_multinode/property-replicates.parquet')
def st(e,s,ix):
    x=e[ix]; m=x.mean(1); sd=x.std(1,ddof=1); u=s[ix].mean(1); return m,sd,u
out={}
n=2400; ix=rng.integers(n,size=(R,n))
for k,g in P.groupby('estimand'):
    g=g.sort_values('replicate'); e=(g.estimate-g.truth).to_numpy(); s=g.std_error.to_numpy(); c=g.covered.to_numpy()
    m,sd,u=st(e,s,ix); q=np.abs(m/sd); h=t.isf(.005,n-1)/np.sqrt(n)
    out[f'primary {k} bias']=q+h<=.25; out[f'primary {k} cov']=floor(c[ix].sum(1),n,.90); r=u/sd; out[f'primary {k} se']=(r*(1-2.8/np.sqrt(2*n))>.8)&(r*(1+2.8/np.sqrt(2*n))<1.2)
for size in (1000,2000,8000):
    n=800; ix=rng.integers(n,size=(R,n))
    for lab in ('multinode_contrast','multinode_policy'):
        g=C[(C.property=='root_n_and_efficiency')&(C.cell==f'{lab}__n_{size}')].sort_values('replicate'); e=(g.estimate-g.truth).to_numpy(); s=g.std_error.to_numpy(); c=g.covered.to_numpy()
        m,sd,u=st(e,s,ix); out.setdefault('_'+lab,[]).append((sd,u))
        if g.role.iloc[0]=='positive':
            h=t.isf(.005,n-1)/np.sqrt(n); out[f'{lab} {size} bias']=np.abs(m/sd)+h<=.25; out[f'{lab} {size} cov']=floor(c[ix].sum(1),n,.90); out[f'{lab} {size} se']=(u/sd>.8)&(u/sd<1.2)
print({k:v.mean() for k,v in out.items() if k[0]!='_' and v.mean()<.999})
J=np.all([v for k,v in out.items() if k[0]!='_'],axis=0); print('primary+ladder joint',J.mean())
for fit in ('multinode','crossfit'):
    a=np.ones(300,bool)
    base=None
    for arm in ('contrast','rule','policy','risk'):
        g=C[(C.property=='interval_calibration')&(C.cell==f'{fit}_{arm}__correctly_specified')].sort_values('replicate')
        if not len(g): continue
        n=len(g)
        if base is None: base=rng.integers(n,size=(300,n))
        e=(g.estimate-g.truth).to_numpy(); s=g.std_error.to_numpy(); c=g.covered.to_numpy(); m,sd,u=st(e,s,base); r=u/sd; hw=2.7/np.sqrt(2*n)
        k=c[base].sum(1); ok=(r*(1-hw)>.93)&(r*(1+hw)<1.07)&floor(k,n,.92)&ceil(k,n,.98); print(fit,arm,r.mean().round(4),ok.mean()); a&=ok
    print(fit,'joint',a.mean())
