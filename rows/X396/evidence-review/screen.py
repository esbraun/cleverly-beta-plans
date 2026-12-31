"""The plan's screen laws, own seeds: is the screen able to tell main from the repair? START STOP j thin"""
import sys, json, warnings
from dataclasses import replace
import numpy as np
warnings.filterwarnings("ignore")
import smoke
from smoke import fresh, draws, addition, c
a,b,j,thin=map(int,sys.argv[1:])
if j==2: truth=-(.011 if thin else .38*.03)
if j==3: truth=(.14**1*(.024-.014) if thin else c._policy_truth())
real=np.random.default_rng
np.random.default_rng=lambda s=None: real([7710]+list(s)[1:] if isinstance(s,list) and s[0]==39638401 else s)
for i in range(a,b):
    draws.clear(); f=fresh(i,j,thin)
    for k,e in f.estimates.items():
        if not k.startswith("ate"): continue
        parts=[r.estimates[k] for r in f.repeats]
        T=[addition(d,one=2 if "[s " in k else 1) for d in draws] if draws else [r._added for r in parts]
        t=0. if j<2 else truth*(-1 if j==2 and not ("[two vs" in k or "[rule vs" in k) else 1)
        v=np.median([p.variance+x+(p.psi-e.psi)**2 for p,x in zip(parts,T)])
        z=replace(e,variance=v,skew_interval=True)
        p0=parts[0]; o=replace(p0,variance=p0.variance+T[0],skew_interval=True) if draws else p0
        h=lambda q:int(q[0]<=t<=q[1])
        main1=p0.ci if draws else replace(p0,variance=p0.variance).ci
        print(json.dumps(dict(i=i,j=j,thin=thin,k=k,t=t,psi=e.psi,main=h(e.ci),fix=h(z.ci),one=h(o.ci),one_main=h(main1),se0=e.variance**.5,se=v**.5,T=int(max(T)>0),w=(z.ci[1]-z.ci[0])/(e.ci[1]-e.ci[0]),w1=(z.ci[1]-z.ci[0])/(o.ci[1]-o.ci[0]))),flush=True)
