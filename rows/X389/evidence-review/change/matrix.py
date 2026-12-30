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
def check(tag,d,target):
    try:
        e=c.CausalStudy(f,design=d).identify(target)
        rows=e.available_methods()
    except Exception as ex: print(tag,type(ex).__name__,str(ex)[:100]);return
    for r in rows:
        try: e.planned_fits(r.name)
        except Exception as ex:
            if r.available and not r.only: print(tag,r.name,type(ex).__name__,str(ex)[:145])
        else:
            if not r.available or r.only: print(tag,r.name,"unexpected pass",r.only)
for cause in [None,{1:"a",2:"b"}]:
    for law in ["none","known","sample","target"]:
        d=c.TimeToEvent("t","e" if cause else "event","a",("u",),causes=cause,cluster="id",weights="w" if law in ("sample","target") else None,treatment_probabilities=k if law!="none" else None,mechanism_law=law if law in ("sample","target") else None)
        for plan in [1,tilt,(0,tilt,0)]:
            check((bool(cause),law,str(plan)[:12]),d,c.RegimeMean({"x":plan}))
for out in ["y",Repeated(["y","z"])]:
    for markov in [None,0]:
        for law in [None,"sample","target"]:
            d=c.LongitudinalTreatment(out,("a","b"),("u",),((),()),cluster="id",markov_order=markov,weights="w" if law else None,treatment_probabilities=(k,None) if law else None,mechanism_law=law)
            for j,plan in enumerate([1,tilt,(0,tilt),(tilt,0)]):
                check((type(out).__name__,markov,law,j),d,c.RegimeMean({"x":plan}))
print("done")
