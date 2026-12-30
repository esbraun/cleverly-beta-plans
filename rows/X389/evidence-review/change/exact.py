from cleverly.interventions import Incremental
import numpy as np, pandas as pd, cleverly as c, sys
from pathlib import Path
assert Path(c.__file__).parents[2].name == sys.argv[1]
rng=np.random.default_rng(17)
def effect(cluster=False,n=400):
    a=rng.integers(2,size=n)
    u=np.zeros(n)
    y=rng.random(n)
    t=1+(y>.1-.02*a).astype(int)+(y>.3+.1*a)+(y>.4+.4*a)
    a,t=np.repeat(a,2),np.repeat(t,2)
    n*=2
    u=np.tile([-1.,1.],n//2)
    f=pd.DataFrame(dict(a=a,u=u,p=.5,t=np.minimum(t,3),e=(t<=3).astype(int),id=np.arange(n)//4))
    d=c.TimeToEvent("t","e","a",("u",),cluster="id" if cluster else None,treatment_probabilities={0:"p",1:"q"})
    f["q"]=.5
    return c.CausalStudy(f,design=d).identify(c.IncrementalMean((Incremental(2.),))),a,t
import warnings
warnings.simplefilter("ignore")
from sklearn.linear_model import LinearRegression
for cl in [False,True]:
    e,a,t=effect(cl)
    for m in ("tmle","gcomp","ipw"):
        kw=dict(outcome_learner=LinearRegression(),pseudo_learner=LinearRegression()) if m=="tmle" else {}
        r=e.estimate(method=m,cross_fit=False,random_state=8,**kw)
        for k,x in enumerate(r.estimates.values(),1):
            y=t<=k
            mu=np.array([y[a==b].mean() for b in [0,1]])
            psi=mu@[1/3,2/3]
            ic=(1+a)*2/3*(y-mu[a])
            if m=="ipw":
                psi=np.average(y,weights=a+1)
                ic=(1+a)*(y-psi)/(1+a).mean()
            if m=="gcomp": ic=(1+a)*2/3*(y-mu[a])*.5/np.bincount(a)[a]*len(a)
            print(cl,m,k,abs(x.psi-psi),abs(ic-x.influence_curve).max())
