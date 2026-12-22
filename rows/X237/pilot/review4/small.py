import warnings; warnings.simplefilter("ignore")
import sys; sys.path.insert(0,".")
import collections,numpy as np
from cleverly.estimators import TMLE
from cleverly.learners import GLM
from tests.studies import clustered_in_sample_tmle as s, replicate_weight_tmle as r
from cleverly.inference.cluster import _arms_vary_by_cluster as gate
import pandas as pd
def ate(f,cov,cl,i): 
    return TMLE(outcome_learner=GLM(),treatment_learner=GLM(),estimands=("ate",),reference=0,random_state=i,simultaneous=False,cross_fit=False,n_jobs=1).fit(f,outcome="Y",treatment="A",covariates=cov,id=cl).single()["ate"]
print("clustered-in-sample-tmle refitted for the ATE alone")
for law in ("unequal_crt","unequal_informative"):
  for J in (40,60,100):
    c=collections.Counter()
    for i in range(40):
        e=ate(s.draw(law,J,60000+i),["W1","W2"],"cluster",i); c[(e.support.row,e.support.label)]+=1
    print(law,J,dict(c))
print("2 covariates, treated by row, few clusters with more rows: main's label; the cap gives 3/J")
for J in (10,12,14,20):
  for m in (10,20,40,100):
    c=collections.Counter()
    for i in range(20):
        g=np.random.default_rng([J,m,i]); ids=np.repeat(np.arange(J),m); n=J*m
        x=g.normal(size=(n,2)); A=g.binomial(1,.5,n); Y=(g.random(n)<g.uniform(.15,.65,J)[ids]+.1*A).astype(int)
        f=pd.DataFrame(dict(W1=x[:,0],W2=x[:,1],A=A,Y=Y,g=ids)); e=ate(f,["W1","W2"],"g",i); c[(e.support.row,e.support.label)]+=1
    print(J,m,dict(c),"3/J=%.2f"%(3/J),"3/n=%.3f"%(3/(J*m)))
print("T59 in-sample cells")
for cell in ("A15","A31","A63","A31m"):
    c=collections.Counter()
    for i in range(6):
        f=r.draw(r.CELLS[cell],i)
        for refit in (False,True):
            try:
                for nm,v in [(p,None) for p in ()]: pass
                b=r.build_designs(r.CELLS[cell],f,i); d=r.causal_data(b,r.CELLS[cell].primary)
                est=r.estimator("A",0,refit=refit); est.estimands=("ate",)
                e=est.fit(d).single()["ate"]; c[(e.support.row,e.support.label,"bounds" if "q_bounds" in e.support.reason or "bounds" in e.support.reason else "nobounds","floor" if "arm support floor" in e.support.reason else "nofloor")]+=1
            except Exception as q: c[(refit,repr(q)[:120])]+=1
    print(cell,dict(c))
