from cleverly.interventions import Incremental
import numpy as np, pandas as pd, cleverly as c, sys
from pathlib import Path
assert Path(c.__file__).parents[2].name == sys.argv[1]
rng=np.random.default_rng(17)
def effect(cluster=False,n=400):
    a=rng.integers(2,size=n)
    u=rng.normal(size=n)
    y=rng.random(n)
    t=1+(y>.1-.02*a).astype(int)+(y>.3+.1*a)+(y>.4+.4*a)
    f=pd.DataFrame(dict(a=a,u=u,p=.5,t=np.minimum(t,3),e=(t<=3).astype(int),id=np.arange(n)//4))
    d=c.TimeToEvent("t","e","a",("u",),cluster="id" if cluster else None,treatment_probabilities={0:"p",1:"q"})
    f["q"]=.5
    return c.CausalStudy(f,design=d).identify(c.IncrementalMean((Incremental(2.),))),a,t
import warnings
warnings.simplefilter("ignore")
for cl in (False,True):
    results=[]
    for j in range(30):
        e,a,t=effect(cl)
        try: r=e.estimate(method="ipw",cross_fit=False,random_state=1)
        except Exception as ex: print(type(ex).__name__,ex); sys.exit()
        w=(1+a)/np.mean(1+a)
        rows=[]
        for k,x in enumerate(r.estimates.values(),1):
            p=np.mean(w*(t<=k))
            ic=w*((t<=k)-p)
            z=ic.reshape(-1,4).sum(1) if cl else ic
            se=z.std(ddof=1)*np.sqrt(len(z))/len(ic)
            if not j: print(cl,k,x.support.label,x.support.row,x.psi,p,x.std_error,se,np.max(abs(ic-x.influence_curve)),x.ci)
            rows.append([x.psi,x.std_error])
        results.append(rows)
    b=np.array(results)
    print(cl,b.mean(0).round(4),b[:,:,0].std(0,ddof=1).round(4))
