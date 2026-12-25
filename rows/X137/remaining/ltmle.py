import sys,tracemalloc,warnings; warnings.simplefilter("ignore"); sys.path.insert(0,"/home/user/cleverly-beta-plans/external-review/library-audit-2026-12-06")
import cleverly,numpy as np,pandas as pd
from harness.data import make; from harness.learners import l0
n,R,meth=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
f,t=make("longitudinal",n=n,p=100,seed=0,n_truth=1000,categorical="codes"); d=dict(t.design); T=len(d["treatment"])
regs={"always":1,"never":0}
for k in range(R-2): regs[f"r{k}"]=[int(b) for b in np.binary_repr(k+1,T)]
s=cleverly.CausalStudy(f,design=cleverly.LongitudinalTreatment(**d)); H=100+10*T+T
kw=dict(outcome_learner=l0("classification"),pseudo_learner=l0("regression"),treatment_learner=l0("classification"),censoring_learner=l0("classification"),random_state=0)
tracemalloc.start(); s.estimate(cleverly.RegimeContrast(regs,reference="never"),method=meth,**kw); print(n,R,meth,"designs",round(tracemalloc.get_traced_memory()[1]/(8*n*H),2))
