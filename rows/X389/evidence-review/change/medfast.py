from cleverly.interventions import Incremental
import numpy as np, pandas as pd, cleverly as c, sys
from pathlib import Path
assert Path(c.__file__).parents[2].name == sys.argv[1]
rng=np.random.default_rng(17)
from cleverly.longitudinal.data import Repeated
import warnings
warnings.simplefilter("ignore")
n=240
f=pd.DataFrame(dict(u=rng.normal(size=n),a=rng.integers(2,size=n),b=rng.integers(2,size=n),p=.5,q=.5,w=rng.uniform(.8,1.2,n),id=np.arange(n)//3,y=rng.integers(2,size=n),z=rng.integers(2,size=n)))
f["t"]=rng.integers(1,4,size=n)
f["e"]=rng.integers(1,3,size=n)*(rng.random(n)<.7)
f.loc[f.e==0,"t"]=3
f["event"]=(f.e>0).astype(int)
k={0:"p",1:"q"}
tilt=Incremental(2.)
from cleverly.learners import GLM
for y in ["y","u"]:
    for t in (c.InterventionalMediation(),c.NaturalMediation(),c.IncrementalMediation((tilt,))):
        d=c.MediatedTreatment(y,"a",("b",),("z",))
        e=c.CausalStudy(f,design=d).identify(t)
        print(y,type(t).__name__,[(x.name,x.only) for x in e.available_methods() if x.available])
        for cf in [True,False]:
            for bound in ([None] if y=="y" else [None,(-5,5)]):
                kw=dict(cross_fit=cf,n_folds=2 if cf else 1,pseudo_learner=GLM(),random_state=7,outcome_learner=GLM(),treatment_learner=GLM(),q_bounds=bound)
                for method in (e.planned_fits,e.estimate):
                    try: out=method(method="tmle",**kw);print('ok',end=" ")
                    except Exception as ex: print(type(ex).__name__,str(ex)[:65],end=" ")
                print()
