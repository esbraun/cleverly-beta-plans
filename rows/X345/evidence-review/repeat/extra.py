import json,numpy as np
from collections import defaultdict,Counter
from importlib import import_module
from tests.studies import stratified_tmle_properties as p,deep_ltmle_stack_properties as d
v,_,a,y=np.array(p.law.SUPPORT).T
for j in range(3):
 for b in range(2):
  z=(v==j)&(a==b)
  u,t=[p.law.PROBS[z&(y==i)].sum() for i in (0,1)]
  print(j,b,(1-u)**2000+(1-t)**2000-2*(1-u-t)**2000)
def cell(f,st):
 x={k.lower():f[k].to_numpy() for k in f}
 k=2*x['v']+x['a'] if st else x['a']
 y=x['y']
 y=np.where(x.get('delta',1)==1,y,np.nan)
 k=np.where(np.isfinite(y),k,-1)
 return [j for j in range(6 if st else 2) if len(w:=y[k==j]) and np.ptp(w)==0]
counts=Counter()
for key in p._payloads():
 c=key[0][-1]
 counts[c]+=1
 if hit:=cell(p._draw(key),True):print(key,hit)
print(counts)
from tests.studies import canonical_tmle as c,canonical_known_mechanism as m
from functools import lru_cache
c.scenario_dgp=lru_cache(None)(c.scenario_dgp)
c.truth_for=lambda dgp:{}
m.law.truth=lru_cache(None)(m.law.truth)
info=json.load(open("scratch/reg.json"))
for k in ["tmle3_stratified","tmle3","known_mechanism","default_bands","band_t_reference","fold_evaluated_cvtmle","missingness_tilt_inference"]:
 if k not in info:continue
 r=info[k]
 for s,(n,R) in r["sizes"].items():
  fn=import_module(r["module"]).draw_scenario
  hits=[i for i in range(R) if cell(fn(s,n,i)[0],k=="tmle3_stratified")]
  print(k,s,R,len(hits),hits[:4])
stats=defaultdict(list)
for key in d.payloads():
 f=d._draw(key)
 x={c:f[c].to_numpy() for c in f}
 for a in [0,1]:
  ok=np.ones(len(f),bool)
  for t in range(1,6):
   y=x[f"Y{t}"]
   ok&=(x[f"A{t}"]==a)&np.isfinite(y)
   if t in [3,5]:stats[a,t].append((ok.sum(),sum(y[ok]),np.ptp(y[ok])==0))
   ok&=y==0
for k,z in stats.items():
 n,total,hits=np.array(z).T
 q=total.sum()/n.sum()
 print(k,len(z),min(n),sum(hits),np.mean(q**n+(1-q)**n))
