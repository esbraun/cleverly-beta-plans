import warnings
import numpy as np
import pandas as pd
from tests.unit.test_policy_ratio_interval import _mar_fit

def data(j,i):
    r=np.random.default_rng([1844529071,j+1,i,19])
    p,t,b,h=[(.25,.4,.65,.22),(.25,.4,.01,.22),(.5,.5,.002,.01),(.012,.5,.02,.9)][j]
    w=r.choice(2,2000,p=[1-p,p])
    a=r.binomial(1,t,2000)
    m=r.binomial(1,np.where(a*w,b,.9))
    q=np.array([[.01,.3],[.05,h]] if j==2 else [[.05,.05],[.05,h]])
    y=r.binomial(1,q[a,w])
    return pd.DataFrame(dict(W=w,A=a,Y=np.where(m,y,np.nan),R=m,Z=np.arange(2000)//4)),q,p,t

def hand(f,g):
    return f.contrast(lambda x:x@g,['ey1','ey0','ey_obs'][:len(g)],gradient=lambda x:np.array(g,float))

if __name__=='__main__':
    with warnings.catch_warnings(record=True) as ws:
        d=data(2,0)[0]
        f=_mar_fit(d)
        print(d.groupby(['A','W']).R.sum())
        for a in [f['ey1'],f['ate'],hand(f,[1,-1]),hand(f,[1,-.99]),hand(f,[.5,.5])]:
            print(a.psi,a.std_error,a.ci,a._added,a._inherited_flag,a.support)
        print([w.category.__name__ for w in ws])
