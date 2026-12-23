import sys; sys.path.insert(0,'/tmp/x322-review')
from proto import *
from collections import Counter
import tests.studies.refuter_calibration_band as B, tests.studies.ovb_limit_coverage as O
def ev(pol,dose,df,U,tol): return shift_text(pol,dose,lambda:df,lambda:U,tol)
for tol in (1e-9,0.0):
    c=Counter(); hs=[]; strict=0
    for s in range(1000):
        f=B.draw_point(2000,s); a=f.A.to_numpy(); U=B.point_upper(f)
        c[ev(B.POINT_POLICY,a,f,U,tol).split('(')[0]]+=1; hs.append(np.mean(a+.5>=U))
    print("PJ1 tol",tol,dict(c),"held share",min(hs),max(hs))
    c=Counter(); hs=[]
    for s in range(1000):
        f=B.draw_panel(2000,s)
        t=[]
        for k in (1,2,3):
            a=f[f"A{k}"].to_numpy(); U=B.panel_upper(f,k); t.append(ev(B.REGIMENS["up"].plan[k-1],a,f,U,tol).split('(')[0]); hs.append(np.mean(a+.25>=U))
        c[tuple(t)]+=1
    print("LJ1 tol",tol,dict(c),"held share",min(hs),max(hs))
# large n for exact ties
f=B.draw_point(2_000_000,1); print("PJ1 n=2e6", ev(B.POINT_POLICY,f.A.to_numpy(),f,B.point_upper(f),1e-9), "tol0",ev(B.POINT_POLICY,f.A.to_numpy(),f,B.point_upper(f),0.))
f=B.draw_panel(1_000_000,1); print("LJ1 n=1e6",[ev(B.REGIMENS["up"].plan[k-1],f[f"A{k}"].to_numpy(),f,B.panel_upper(f,k),1e-9) for k in (1,2,3)])
c=Counter(); from cleverly.interventions import Shift
for s in range(1000):
    f,_=O.draw_from_seed("O5",2000,s); c[ev(Shift(1.,cap=3.),f.A.to_numpy(float),f,None,1e-9)]+=1
print("O5",dict(c))
# doses piled exactly on the knee / band edges
f=B.draw_point(20000,3); U=B.point_upper(f); a=f.A.to_numpy().copy(); a[:5000]=(U-.5).to_numpy()[:5000] if hasattr(U,'to_numpy') else (U-.5)[:5000]; a[5000:9000]=U[5000:9000]
print("piled on knee: tol 1e-9",ev(B.POINT_POLICY,a,f,U,1e-9),"| tol 0",ev(B.POINT_POLICY,a,f,U,0.))
# size tolerance: |a| large
for off in (1e3,1e6,1e7,1e8): 
    d=((a+off)+.5)-(a+off); print("offset",off,"max rel dev of size",np.abs(d-.5).max()/.5)
