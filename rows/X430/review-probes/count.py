"""The union of X430 is a count that the fit already holds when rules read baseline only."""
import os,sys,runpy,contextlib,io
from itertools import product
sys.path[:0]=[os.environ["PROBES"]+"/../probes"]
import numpy as np
b=io.StringIO()
with contextlib.redirect_stdout(b): m=runpy.run_path(os.environ["PROBES"]+"/../probes/reproduce.py")
x,z=m["x"]._record,m["z"]._record
def paths(r): return np.stack([np.asarray(p)[:,1]>.5 for p in r.policies],1) if hasattr(r,"policies") else None
print([f for f in dir(x) if not f.startswith("_")])
d=m["data"]; s=d.S.to_numpy(int)
for r,rules in((x,m["X"]),(z,m["Z"])):
    want=np.array([list(p) for p in rules],int)[s]
    got=np.stack([c[:,1] for c in r.chances],1)
    print("plan held for every row, followers or not:",np.array_equal(got,want))
X,Z=(np.stack([c[:,1] for c in r.chances],1) for r in(x,z))
a=d.A.to_numpy();B=d.B.to_numpy()
early=(X[:,0]==1)&(Z[:,0]==0); level=(X[:,1]==1)&(Z[:,1]==0)
from cleverly.inference.delta import reference_quantile
from cleverly.inference import _hidden as h
k=len(d)*float(reference_quantile(.05)); e=m["e"]
[(mask,full)]=h._full_levels(x,z,.05,(1.,-1.),(1,0)); fl=h.hidden_variance(x,z,.05)
F_,L_=k*full**.5,k*fl**.5; U=.975*(early|level).sum()
N=min(F_+L_,max(F_,L_,U)); print("people",early.sum(),level.sum(),(early|level).sum(),"full",F_,"floor",L_,"today",F_+L_,"counted",N,"shift",.9*60)
print("width ratio, variance part only",(( e.variance-e._added+(N/k)**2)/e.variance)**.5 if e.variance>e._added else ("sd",e.std_error,e._added**.5))
