import numpy as np, pop
from pop import ex, lg
deltas=[0.5,2.0]
L=pop.law_S("S"); nu0=L.truth
s0=pop.ipsi_effects(pop.ipsi_fit(L,nu0,deltas),deltas)
nu={a:b.copy() for a,b in nu0.items()}
for a in (0,1): nu["Q"][:,a]=ex(lg(nu0["Q"][:,a])+2.0*(2*a-1))
print("q(1|a,W) range under q2:", [f"{nu['Q'][:,a].min():.3f}-{nu['Q'][:,a].max():.3f}" for a in (0,1)])
_, st = pop.ipsi_fit(L,nu,deltas,max_iter=60,return_state=True)
orig=pop.tilt
def full(off,C,y,w,iters=200,tol=1e-14): return orig(off,C,y,w,iters=200,tol=tol)
pop.tilt=full; pop.GITER=200
est=pop.ipsi_fit(L,nu,deltas,max_iter=300); e=pop.ipsi_effects(est,deltas)
print(f"full solve per nuisance: passes {est['_iter']} max|score| {est['_score']:.1e} max|bias| {max(abs(e[x]-s0[x]) for x in e):.2e}")
