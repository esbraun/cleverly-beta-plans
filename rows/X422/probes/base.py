import warnings
import numpy as np
import pandas as pd
from scipy.special import expit
from tests.unit._capability_sweep_support import _iptw

def draw(i,n=200,o=2):
    r=np.random.default_rng([422937239,71,n,i+1])
    x,z=r.normal(size=(n,2)).T
    p=expit(o*(x-z/2))
    a=r.binomial(1,p)
    return pd.DataFrame(dict(Y=a+x+z*z+r.normal(size=n),A=a,W1=x,W2=z)),p

def fit(d,p,known,**opts):
    kw=dict(treatment_probabilities=np.c_[1-p,p]) if known else {}
    if known: opts.setdefault("g_bounds",(1e-8,1-1e-8))
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        f=_iptw(tol=1e-10,max_iter=1000,random_state=422937239,**opts).fit(
            d,outcome="Y",treatment="A",**kw).single()
    return f,sorted({v.category.__name__ for v in w})

if __name__=="__main__":
    d,p=draw(0)
    for k in (True,False):
        for c in (0,7):
            f,w=fit(d.assign(Y=d.Y+c),p,k)
            e=f.estimates["ate"]
            print(k,c,e.psi,f.inference_status,e.support.label,w)
            if k: print(e.std_error,e.ci)
