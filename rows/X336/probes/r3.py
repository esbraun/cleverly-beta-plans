import sys; sys.path.insert(0,"/tmp/x336"); sys.path.append("/home/user/cleverly-tmle")
from law import *
from cleverly.learners import GLM
from cleverly.msm import MSM
from cleverly.longitudinal import LTMLE,LongitudinalData,IPSI
import cleverly
def show(t,fn):
    try: r=fn(); e=r.estimates
    except Exception as x: print("==",t,"RAISED",type(x).__name__,str(x)[:260]); return
    print("==",t)
    for n,x in e.items():
        if n.startswith("ey") : continue
        print(f"  {n:30s} {x.psi:7.3f} se={np.sqrt(x.variance):.3f} {x.inference} df={x.reference_df} | {x.support.label}: {x.support.reason[:150]}")
G=dict(outcome_learner=GLM(family="binomial"),treatment_learner=GLM(family="binomial"),random_state=0,cross_fit=False)
def d(a,V):
    v=np.asarray(V["S"],float); return np.column_stack([np.ones_like(v),np.full_like(v,a),v,a*v])
def msm(f,cl=False,rep=False,**ex):
    kw={}
    if rep: kw.update(weights="wt",replicates=JK)
    if cl: kw.update(id="psu")
    f=f.assign(p1=np.where(f.S==1,.98,.5)); f["p0"]=1-f.p1
    return TMLE(msm=MSM(design=d,terms=("1","a","s","as"),design_kind="known"),estimands=["msm"],**(G|ex)).fit(CausalData.from_frame(f,outcome="Y",treatment="A",covariates=["W","S"],treatment_probabilities={1:"p1",0:"p0"},**kw)).single()
for k in (0,1,500):
    f=frame(1,k=k)
    show(f"msm cluster k={k}",lambda:msm(f,cl=True)); show(f"msm rep k={k}",lambda:msm(f,rep=True))
    show(f"msm refit k={k}",lambda:msm(f,rep=True,replicate_variance="refit")); show(f"msm jack k={k}",lambda:msm(f,cl=True,cluster_variance="jackknife",cross_fit=True))
f=frame(1,k=500)
for r,c in((None,None),(1,None),(None,1)): show(f"proj support rep={r} cl={c}",lambda:effect(f,r,c).estimate(**L))
a=assess(f,rep=1); print(a["calibration[S]"].support)
