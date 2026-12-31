"""Solver residue in the initial predictions decides the added variance. Args: start stop."""
import sys,warnings; warnings.filterwarnings("ignore")
import numpy as np, trial
from reproduce import ai,contrast
from trial import draws,addition
cuts=trial._cuts
def T(D,edit=None,**k):
    trial._cuts=cuts if edit is None else (lambda w,m,y,p,a:cuts(w,m,y,edit(p),a))
    try: return addition(D,**k)
    finally: trial._cuts=cuts
snap=lambda p:np.where(p<1e-8,0.,p)
for form in ("targeted","one_step"):
    for i in range(int(sys.argv[1]),int(sys.argv[2])):
        draws.clear(); f,_=ai(i,1,form); V=contrast(f)[1].variance; D=draws[-1]
        r=np.random.default_rng(i)
        # values that are 0 in exact arithmetic, moved by a residue of 1e-11 that takes 5 levels, as 5 folds give
        fold=r.integers(0,5,4000)
        def jit(p,c=[0]):
            z=r.uniform(0,1e-11,5)[r.integers(0,5,p.size)]; return np.where(p<1e-8,z,p)
        t=T(D); s=T(D,snap); J=[T(D,jit) for _ in range(20)]; S=[T(D,lambda p:snap(jit(p))) for _ in range(5)]
        print(form,i,*["%.5f"%np.sqrt(V+x) for x in (0,t,s,min(J),max(J),min(S),max(S))],flush=True)
