"""Complete validation-fold reports. Unregistered fixed screens."""
import sys,time
import numpy as np
import pandas as pd
from unittest.mock import patch
import reset as z
import screen as s

def sample(name,i):
    rng=np.random.default_rng([424,57311,1+thin,i,27])
    w=rng.binomial(1,.25,2000)
    g=np.array([.4,.004 if thin else .4])
    q=np.array([[.05,.05],[.05,.22]] if thin else [[.3,.3],[.38,.48]])
    a=rng.binomial(1,g[w])
    y=rng.binomial(1,q[a,w])
    pw=np.array([.75,.25])
    t=1-q[0]@pw/((q[0]*(1-g)+q[1]*g)@pw)
    return pd.DataFrame(dict(A=a,W=w,Y=y)),t

def one(i):
    z.bound.clear()
    f,t,_=s.fit('complete',i,'fold')
    e=f['paf']
    assert len(z.bound)==1
    old,new=z.bound[0]
    base=z.replace(e,_contrast=z.replace(e._contrast,bound=old))
    lo,hi=e.ci
    assert e.std_error>=base.std_error-1e-10 and np.isfinite([lo,hi]).all()
    return [e.psi,e.std_error,lo<=t<=hi,base.ci[0]<=t<=base.ci[1],
            new>old+1e-12,e.support.label,str(e.inference)]

with patch.object(s,'sample',sample),patch.object(s.res,'attributable',z.bind),patch.object(
        z.Policy,'pooled',staticmethod(z.pool)):
    for name in sys.argv[1:]:
        thin=int(name=='thin')
        start=time.process_time()
        rows=[]
        for i in range(1000):
            rows.append(one(i))
            if i in (0,9) or i%100==99:
                print(name,i+1,round(time.process_time()-start,2),flush=True)
        d=pd.DataFrame(rows,columns='psi se hit base moved label status'.split())
        print(d.groupby(['label','status']).agg({'hit':['size','sum'],'base':'sum','moved':'sum'}))
        print('all',d.hit.mean(),d.se.mean()/d.psi.std(),len(z.after),flush=True)
