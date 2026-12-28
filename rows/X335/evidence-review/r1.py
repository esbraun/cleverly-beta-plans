"""R1: dispersion of the SE ratio, chance to meet its gate, and which wrong terms the gate would see."""
import numpy as np, pandas as pd, regimen_copy as R
g=np.random.default_rng(1); d=pd.read_csv("rare.csv"); d=d[~d.t1]; e=(d.psi-d.truth).to_numpy(); v=d["var"].to_numpy(); C=d.exactg.to_numpy(); n=len(d)
def read(add,name):
    s=np.sqrt(v+add); B=[(s[i].mean()/e[i].std()) for i in g.integers(0,n,(1000,n))]
    c=R.covers(d.psi,v+add,d.truth).mean(); print(f"{name:22s} coverage {c:.4f} ratio {s.mean()/e.std():.4f} sd*sqrt(n) {np.std(B)*n**.5:.3f}"); return s.mean()/e.std(),np.std(B)*n**.5
r,k=read(np.maximum(C,0),"as planned")
for nm,a in [("no term",0*C),("half",np.maximum(C,0)/2),("twice",2*np.maximum(C,0)),("T*T",d.exactg_sq.to_numpy()),("ten times",10*np.maximum(C,0))]: read(a,nm)
# pooled ratio: plan .9609 (4,480), first review .952 (7,232), these draws
N=np.array([4480,7232,n]); pool=(N*np.array([.9609,.952,r])).sum()/N.sum(); print("pooled ratio",round(pool,4),"from",N.sum())
for start,se0 in [("plan's own .9609, .707",None),("pooled",k/N.sum()**.5)]:
    base,kk=(.9609,.7071) if se0 is None else (pool,k)
    for m,S in [(16000,32000)]:
        t=base+(kk/m**.5 if se0 is None else se0)*g.standard_normal(400000); seen=t+kk/S**.5*g.standard_normal(400000)
        print(start,"chance that the ratio's 99% interval stays at or above .93 at 32,000:",round((seen-2.5758*kk/S**.5>=.93).mean(),4))
