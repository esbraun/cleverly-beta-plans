import sys,time,warnings,tracemalloc,json
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
from prof_point_common import make, L0
from sklearn.linear_model import LogisticRegression
from cleverly.estimators import CTMLE
n,p,strat=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
data=make(n,p); X=n*p*8/1e6
kw={}
if strat=="ordered": kw=dict(ordering=[f"w{i}" for i in range(p)])
if strat=="discrete": kw=dict(candidates=[["w0","w1"],["w0","w1","w2"]])
e=CTMLE(strategy=strat,outcome_learner=LogisticRegression(),treatment_learner=L0(),random_state=0,estimands=["ate"],**kw)
tracemalloc.start(); b=tracemalloc.get_traced_memory()[0]; t=time.time(); r=e.fit(data); pk=tracemalloc.get_traced_memory()[1]-b
print(json.dumps(dict(n=n,p=p,strat=strat,wall=round(time.time()-t,1),peak_MB=round(pk/1e6),design_MB=round(X),nvec=round(pk/(8*n),1))))
