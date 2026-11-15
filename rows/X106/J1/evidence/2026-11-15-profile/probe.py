import argparse, json, resource, time, sys
import numpy as np
from sklearn.linear_model import LogisticRegression
from cleverly.learners import GLM
from cleverly.datasets import make_point_survival
from cleverly.longitudinal import LongitudinalData, SurvivalCTMLE
p=argparse.ArgumentParser();p.add_argument('--n',type=int);p.add_argument('--times',type=int,default=2)
p.add_argument('--p',type=int,default=2);p.add_argument('--trace',action='store_true');a=p.parse_args()
grid=list(range(1,a.times+1))
frame,_=make_point_survival(n=a.n,seed=20261114,n_times=a.times)
base=['W1','W2']
if a.p>2:
    extra=np.random.default_rng(20261115).normal(size=(a.n,a.p-2))
    for j in range(a.p-2):
        frame[f'X{j+3}']=extra[:,j]; base.append(f'X{j+3}')
data=LongitudinalData.from_time_to_event(frame,time='time',event='event',treatment='A',baseline=base,grid=grid)
eng=SurvivalCTMLE({'always':1,'never':0},outcome_learner=GLM(family='binomial'),n_folds=3,random_state=20261114,simultaneous=False,horizons=grid,survival_model='hazard',selection_folds=3)
if a.trace:
    import tracemalloc; tracemalloc.start(25)
t=time.perf_counter();r=eng.fit(data);el=time.perf_counter()-t
out=dict(n=a.n,s=el,rss_mib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024)
if a.trace:
    out['tm_peak_mib']=tracemalloc.get_traced_memory()[1]/2**20
import hashlib, dataclasses
def feed(h,v,depth=0):
    if depth>6: h.update(type(v).__name__.encode()); return
    if isinstance(v,np.ndarray): h.update(str(v.dtype).encode()+str(v.shape).encode()); h.update(np.ascontiguousarray(v).tobytes() if v.dtype!=object else repr(v.tolist()).encode())
    elif dataclasses.is_dataclass(v) and not isinstance(v,type):
        for f in dataclasses.fields(v):
            if f.name in ('target_solves','candidate_pairs'): continue
            h.update(f.name.encode()); feed(h,getattr(v,f.name),depth+1)
    elif isinstance(v,dict):
        for k in sorted(v,key=repr): h.update(repr(k).encode()); feed(h,v[k],depth+1)
    elif isinstance(v,(list,tuple)):
        for x in v: feed(h,x,depth+1)
    elif isinstance(v,(int,float,str,bool,type(None),np.generic)): h.update(repr(v).encode())
    else: h.update(type(v).__name__.encode())
d={}
for name in ("estimates","selection"):
    h=hashlib.sha256(); feed(h,getattr(r,name)); d[name]=h.hexdigest()[:16]
h=hashlib.sha256(); feed(h,{k:getattr(r,k) for k in ("fits",) if hasattr(r,k)}); d["fits"]=h.hexdigest()[:16]
out["digest"]=d; out["solves"]={str(k):[getattr(v,"target_solves",None),getattr(v,"candidate_pairs",None)] for k,v in r.selection.items()}
print(json.dumps(out))
