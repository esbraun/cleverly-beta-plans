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
from sklearn.linear_model import LinearRegression,LogisticRegression
for out in ["y",Repeated(["y","z"])]:
    for law in ["sample","target"]:
        d=c.LongitudinalTreatment(out,("a","b"),("u",),((),()),cluster="id",markov_order=0,weights="w",treatment_probabilities={"a":k},mechanism_law=law)
        for j,plan in enumerate([(0,tilt),(tilt,0)]):
            e=c.CausalStudy(f,design=d).identify(c.RegimeMean({"x":plan}))
            names={r.name for r in e.available_methods() if r.available}
            print(type(out).__name__,law,j,names)
            for m in ["tmle","ipsi","gcomp","ipw","parametric_gformula","sdr"]:
                kw=dict(random_state=6)
                if m in ["tmle","ipsi","sdr"]: kw.update(n_folds=2,repeats=2,pseudo_learner=LinearRegression(),outcome_learner=LinearRegression(),treatment_learner=LogisticRegression())
                for call in [e.planned_fits,e.estimate]:
                    try: result=call(method=m,**kw)
                    except Exception as ex:
                        if m in names: print("unexpected",m,call.__name__,type(ex).__name__,str(ex)[:100])
                    else:
                        if m not in names: print("unexpected pass",m,call.__name__)
