import warnings; warnings.simplefilter('ignore')
import numpy as np, pandas as pd
from tests.unit import _capability_sweep_support as s
from scipy.special import expit
def data(seed,n,o):
    r=np.random.default_rng(seed); w=r.normal(size=(n,2)); a=r.binomial(1,expit(o*(w[:,0]-.5*w[:,1])))
    return pd.DataFrame(dict(Y=a+w[:,0]+w[:,1]**2+r.normal(size=n),A=a,W1=w[:,0],W2=w[:,1]))
def f(d): 
    x=s._iptw(tol=1e-10,max_iter=1000).fit(d,outcome='Y',treatment='A').single().estimates['ate']; return x.psi
for n in (200,1000,5000):
  for o in (.5,2.):
    for c in (7,1e3):
        G=[]; H=[]
        for seed in range(12):
            d=data(seed,n,o)
            try: p=f(d); q=f(d.assign(Y=d.Y+c)); G.append(q-p); H.append(p-1)
            except Exception as e: G.append(np.nan); err=str(e)[:90]
        print(n,o,c,'rms shift gap %.3g max %.3g  rms error of ATE %.3g'%(np.sqrt(np.nanmean(np.square(G))),np.nanmax(np.abs(G)),np.sqrt(np.mean(np.square(H)))),flush=True)
