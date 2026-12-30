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
from sklearn.linear_model import LinearRegression,LogisticRegression
e,a,t=effect()
for cl in (False,True):
    e,a,t=effect(cl)
    for m in ["tmle","gcomp","parametric_gformula"]:
        kw=dict(cross_fit=False,random_state=10,outcome_learner=LinearRegression(),pseudo_learner=LinearRegression())
        if m=="parametric_gformula": kw=dict(random_state=1,n_draws=10)
        try:
            e.planned_fits(m,**kw)
            r=e.estimate(method=m,**kw)
            for k,x in enumerate(r.estimates.values(),1):
                mu=np.array([[.1,.08],[.3,.4],[.4,.8]])[k-1]
                ic=(1+a)*2/3*((t<=k)-mu[a])
                print(m,cl,k,x.support.label,x.support.row,x.psi,x.std_error,ic.std()/20,np.std(x.influence_curve-ic))
        except Exception as ex: print(type(ex),str(ex)[:300])
