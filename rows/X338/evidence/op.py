import warnings; warnings.simplefilter("ignore")
import numpy as np,pandas as pd,sys
sys.argv=["r",".25","-0.8","1500","1"]
src=open("/home/user/cleverly-beta-plans/rows/X338/evidence/ret.py").read().split("def one(s)")[0]; exec(src)
d=law(1500,np.random.default_rng(1))
f=BlipProjection(features={2:["W"]},g_bounds=(.25,1.),n_folds=1,outcome_learner=GLM(),pseudo_learner=GLM(),treatment_learner=GLM(),simultaneous=False,random_state=1).fit(d,outcome="Y",treatment=["A1","A2"],censoring=["C1","C2"],baseline=["W"],time_varying=[[],["L2"]])
from cleverly.longitudinal import LTMLE
from cleverly.msm import MSM
X=lambda l,h,w: np.column_stack([np.ones(len(w)),np.full(len(w),float(str(l)=="always"))])
g=LTMLE({"never":(0,0),"always":(1,1)},reference=None,msm=MSM(design=X,terms=("1","a"),design_kind="known"),g_bounds=(.25,1.),n_folds=1,outcome_learner=GLM(),pseudo_learner=GLM(),treatment_learner=GLM(),censoring_learner=GLM(),simultaneous=False,random_state=1).fit(d,outcome="Y",treatment=["A1","A2"],censoring=["C1","C2"],baseline=["W"],time_varying=[[],["L2"]])
def t(n,c):
    try: r=c(); print(n,"OK",str(type(r).__name__), str(r)[:90].replace("\n"," "))
    except Exception as e: print(n,type(e).__name__,str(e)[:170].replace("\n"," "))
for nm,r in (("blip",f),("msm",g)):
    k=list(r.estimates)[-1]; print("==",nm,k,[m for m in dir(r) if not m.startswith("_") and any(s in m for s in ("sens","curve","refut","assess","plot","contrast","joint","band","test","tidy","frame","summ","tilt","evalue","interval","simul"))])
    a=getattr(r,"assess",None); 
    t("refute",lambda: r.refute() if hasattr(r,"refute") else __import__("cleverly").validation.refute(r))
    t("truncation_curve",lambda: r.truncation_curve([.1,.25]).columns.tolist() if hasattr(r,"truncation_curve") else __import__("cleverly.sensitivity",fromlist=["x"]).truncation_curve(r,[.1,.25]).columns.tolist())
    if a:
        z=a(); print([m for m in dir(z) if not m.startswith("_")][:40])
        s=getattr(z,"sensitivity",None)
        for op in ("evalue","omitted_confounding","marginal_bounds","missingness","tipping_gamma","simulated_confounding","truncation_curve"):
            if hasattr(s,op): t("sens."+op,getattr(s,op))
