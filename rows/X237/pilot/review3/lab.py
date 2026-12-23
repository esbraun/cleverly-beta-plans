import sys; sys.path.insert(0,"/home/user/cleverly-tmle")
import warnings; warnings.simplefilter("ignore")
import numpy as np, collections
from cleverly.estimators import TMLE
from cleverly.learners import GLM
from cleverly.inference.cluster import _arms_vary_by_cluster as gate
from tests.studies import clustered_few_cluster_properties as p
f=p.draw("equal10",10,700001); e=p.fit_estimate("tmle_in_sample",f,10); print("T11 study fit J10:",e.support.reason[:500]); 
f=p.draw("equal10",20,700001); e=p.fit_estimate("tmle_in_sample",f,20); print("T11 study fit J20:",e.support.reason[:500])
for s in ("equal10","unequal_informative"):
  for J in (10,20,30):
    c=collections.Counter(); why=collections.Counter()
    for i in range(40):
        f=p.draw(s,J,700000+i)
        for nm,b in (("GLM",GLM()),):
            try:
                e=TMLE(outcome_learner=GLM(),treatment_learner=b,estimands=("ate",),reference=0,random_state=i,simultaneous=False,cross_fit=False,n_jobs=1).fit(f,outcome="Y",treatment="A",covariates=["W1","W2"],id="cluster").single()["ate"]
                c[(e.support.row,e.support.label,e.inference)]+=1
                if e.support.label!="supported": why[e.support.reason[:200]]+=1
            except Exception as q: c[repr(q)[:80]]+=1
    print(s,J,dict(c),why.most_common(1))
from tests.studies import replicate_weight_tmle as r
import inspect
for c in ("A15","A31","A63"):
    f=r.draw(r.CELLS[c],0); print(c,list(f.columns)[:8])
print(inspect.signature(r.estimator)); print([n for n in dir(r) if "fit" in n.lower()])
