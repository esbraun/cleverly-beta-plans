import sys; sys.path.insert(0,"/tmp/x336"); sys.path.append("/home/user/cleverly-tmle")
from law import *
from cleverly.learners import GLM
from cleverly.longitudinal import LTMLE, SDR, IPSI, BlipProjection
from cleverly.msm import MSM
from tests.unit.test_working_model_constant_cells import _panel,_model,REGIMENS
from cleverly.longitudinal import LongitudinalData
import warnings
def _fit(E,fr,c,**s):
    o=dict(outcome_learner=LogisticRegression(),treatment_learner=LogisticRegression(),censoring_learner=LogisticRegression(),n_folds=1,random_state=0,simultaneous=False,pseudo_learner=LinearRegression())|s
    return E(**o).fit(LongitudinalData.from_frame(fr,**c))
def show(t,fn):
    try: r=fn(); e=r.estimates
    except Exception as x: print("==",t,"RAISED",type(x).__name__,str(x)[-520:]); return
    print("==",t)
    for n,x in e.items():
        if "regimen" in n and not n.startswith("msm"): continue
        print(f"  {n:34s} {x.psi:7.3f} se={np.sqrt(x.variance):.3f} {x.inference} df={x.reference_df} show={x.supplies_inference}")
G=dict(outcome_learner=GLM(family="binomial"),treatment_learner=GLM(family="binomial"),random_state=0,cross_fit=False)
f=frame(1)
show("proj refit",lambda:effect(f,1).estimate(**(G|dict(replicate_variance="refit"))))
show("proj cluster jack",lambda:effect(f,None,1).estimate(**(G|dict(cluster_variance="jackknife",cross_fit=True))))
def d(a,V):
    v=np.asarray(V["S"],float); return np.column_stack([np.ones_like(v),np.full_like(v,a),v,a*v])
for t,kw,ex in (("plain",{},{}),("rep",dict(weights="wt",replicates=JK),{}),("rep refit",dict(weights="wt",replicates=JK),dict(replicate_variance="refit"))):
    show("TMLE msm empty "+t,lambda:TMLE(msm=MSM(design=d,terms=("1","a","s","as"),design_kind="known"),estimands=["msm"],**(G|ex)).fit(CausalData.from_frame(f,outcome="Y",treatment="A",covariates=["W","S"],**kw)).single())
# longitudinal
def reps(fr):
    n=len(fr); psu=np.arange(n)%J; fr=fr.assign(psu=psu,wt=1.0)
    return pd.concat([fr,pd.DataFrame({f"jk{g}":np.where(psu==g,0.,J/(J-1)) for g in range(J)})],axis=1)
for kind in ("silent","empty"):
  for route in ("plain","rep","refit","jack"):
    fr,c=_panel("end",silent=kind=="silent"); fr=reps(fr); s={}
    if kind=="empty":
        fr=fr[~((fr.V==1)&(fr.A1==0))].reset_index(drop=True)
    if route in("rep","refit"): c=c|dict(weights="wt",replicates=JK)
    if route=="refit": s=dict(replicate_variance="refit",outcome_learner=GLM(family="binomial"),treatment_learner=GLM(family="binomial"),censoring_learner=GLM(family="binomial"),pseudo_learner=GLM())
    if route=="jack": c=c|dict(id="psu"); s=dict(cluster_variance="jackknife",outcome_learner=GLM(family="binomial"),treatment_learner=GLM(family="binomial"),censoring_learner=GLM(family="binomial"),pseudo_learner=GLM())
    for nm,E,link in (("LTMLE",LTMLE,"logit"),("SDR",SDR,"identity")):
        if nm=="SDR" and route in("refit","jack"): continue
        show(f"{nm} {kind} {route}",lambda:_fit(E,fr,c,regimens=REGIMENS,msm=_model(link),**s))

from tests.unit.test_replicate_weights_longitudinal import _jk1_frame
fr,des=_jk1_frame()
D=dict(outcome="y",treatment=["a1","a2"],baseline=["w"],time_varying={2:["l1"]},weights="wt")
def bl(**k): return BlipProjection([1],random_state=0,n_folds=1,outcome_learner=LogisticRegression(),treatment_learner=LogisticRegression()).fit(LongitudinalData.from_frame(fr,**(D|k)))
show("blip replicate",lambda:bl(replicates=des))
