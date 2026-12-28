"""Registered long-horizon arms where some draw has an empty history: the study's own fit of each arm, every draw fitted. horizon5.py TAG FITSET FIRST LAST"""
import sys, warnings; warnings.filterwarnings("ignore")
import proto3 as z, numpy as np
from tests.studies import long_horizon_properties as P
tag,name,a,b=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); f=next(x for x in P.fit_sets(tag) if x.name==name)
for r in range(a,b):
    d=P.draw((tag,name,r,1,f.n))
    for arm in f.arms:
        if arm.joint: continue
        try: fit,res=P.estimate(arm,d)
        except Exception as e: print(tag,arm.cell,r,"ERR",type(e).__name__,str(e)[:80],flush=True); continue
        if res is None: print(tag,arm.cell,r,"separate",flush=True); continue
        m={(l,h):(U,B) for l,c,h,U,B in z.read(res)}
        s=sum(U*(x.psi_scaled*(1-x.psi_scaled))**.5 for (l,h),(U,_) in m.items() for x in [next(q for q in res.fits.values() if q.regimen.label==l)])
        print(tag,arm.cell,arm.role,f.n,r,"U",round(sum(u for u,_ in m.values()),6),"B mean",round(max([b for _,b in m.values()] or [0]),4),"B reported",round(s/fit.std_error,4),flush=True)
