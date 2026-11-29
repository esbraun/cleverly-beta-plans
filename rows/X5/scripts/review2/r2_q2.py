import numpy as np, pop, time
from pop import ex, lg
deltas=[0.5,2.0]
L=pop.law_S("S"); nu0=L.truth
s0=pop.ipsi_effects(pop.ipsi_fit(L,nu0,deltas),deltas)
for k in (2.0,1.5):
  for mi in (50,200):
    nu={a:b.copy() for a,b in nu0.items()}
    for a in (0,1): nu["Q"][:,a]=ex(lg(nu0["Q"][:,a])+k*(2*a-1))
    t=time.time(); est=pop.ipsi_fit(L,nu,deltas,max_iter=mi); e=pop.ipsi_effects(est,deltas)
    print(f"q logit {k:+.1f}(2a-1) max_iter {mi}: passes {est['_iter']} max|score| {est['_score']:.1e}  max|bias| {max(abs(e[x]-s0[x]) for x in e):.2e}  {time.time()-t:.0f}s", flush=True)
