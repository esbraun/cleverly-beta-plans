"""An ordinary working model (intercept + rule) against the plan's saturated-by-term one, on full samples."""
import fix
from routes import *
def des(kind):
    f=dict(cell=lambda p,h,x:np.column_stack([np.full(len(x),float(p=="ctl")),np.full(len(x),float(p!="ctl"))]),
           slope=lambda p,h,x:np.column_stack([np.ones(len(x)),np.full(len(x),float(p!="ctl"))]))[kind]
    return MSM(design=f,terms=("ctl","risk") if kind=="cell" else ("base","risk"),design_kind="known")
def F(x): return "%.5f se %.1e %s"%(x.psi,x.plugin_std_error,x.inference)
c=np.zeros(8,int); n=0
for s in range(40):
    d=law([408991,s],p=(.5,.995))
    if not (d.E2[d.W==d.A]==1).all(): continue
    n+=1
    a=seeded(d); m=seeded(d,msm=des("slope"),horizons=[2],reference=None); k=seeded(d,msm=des("cell"),horizons=[2],reference=None)
    K=[x for x in m.estimates if "risk" in x]; A=list(m.estimates)
    T=.9975; q=1-.9*.8; dT=T-(.5*T+.5*q)
    r=dict(T_direct=(total(a),T),T_cell=(k.contrast(lambda x:float(x.sum()),[z for z in k.estimates if "risk" in z]),T),T_slopeMSM=(m.contrast(lambda x:float(x.sum()),A,scale="level"),T),
           dT_direct=(a.contrast(lambda x:float(x.sum()),[f"ate_regimen[rule vs ctl, {z} @ t=2]" for z in "PQ"]),dT),dT_slopeMSM=(m.contrast(lambda x:float(x.sum()),K),dT))
    if n==1: tab={z:[0,0,0] for z in r}
    for z,(e,t) in r.items():
        tab[z][0]+=e.supplies_inference; h=abs(e.psi-t)<=1.96*e.plugin_std_error; tab[z][1]+=h
        if n==1: print(z,F(e))
print("full samples",n,"[kept by the plan's rule, today's interval covers]",tab)
