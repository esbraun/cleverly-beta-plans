import warnings,numpy as np,pandas as pd
from cleverly.longitudinal import LTMLE,DynamicRegimen
from cleverly.interventions import ModifiedPolicy,FittedPolicy
from sklearn.linear_model import LinearRegression,LogisticRegression
from cleverly.msm import MSM
from cleverly.longitudinal.sequential import constant_nodes
from cleverly.longitudinal.estimator import _separated
warnings.simplefilter("ignore")
n=400;g=np.random.default_rng(385)
w=g.random(n); a=g.integers(2,size=n)
f=pd.DataFrame(dict(A=a,W=w,Y=np.zeros(n)))
def fitted(frame):
 return ModifiedPolicy("to",apply=lambda a,h:1.*(h['W']>.5),policy_kind='known')
d=DynamicRegimen('r',(FittedPolicy('p',fit=fitted,target='fold_average'),))
cols=dict(outcome="Y",treatment=["A"],baseline=["W"],time_varying=[[]])
for s in range(10):
 f.Y=0.; f.loc[g.choice(np.flatnonzero((w<.5)&(a==0)),3,False),'Y']=1.
 try:
  r=LTMLE({"r":d},n_folds=2,random_state=s,outcome_learner=LinearRegression(),treatment_learner=LogisticRegression()).fit(f,**cols)
  fit=next(iter(r.fits.values()))
  st=fit.steps[-1]; keep=st.clever!=0
  print(s,constant_nodes(fit),_separated(fit),[x.separation is not None for x in st.fluctuation.folds],np.ptp(f.Y[keep&(a==1)]),r.estimate.inference)
  if _separated(fit): break
 except Exception as e: print(type(e).__name__,str(e)[:160]);break
def design(label,t,h):
 return np.tile([1.,float(label=='r')],(n,1))
model=MSM(design=design,terms=("base","r"),link="identity",design_kind="known")
d=DynamicRegimen("r",(lambda h:1.*(h["W"]>.5),),rule_kind="known")
f.Y=np.where((a==1)&(w>.5),0.,g.binomial(1,.2,n))
f["Z"]=np.where(f.Y,np.nan,g.binomial(1,.2,n))
for k in (1,2):
 try:
  r=LTMLE({"never":0,"r":d},msm=model,survival_model="hazard",targeting="one_step",
   n_folds=1,random_state=0,outcome_learner=LogisticRegression(),treatment_learner=LogisticRegression()).fit(
   f,outcome=["Y","Z"][:k],treatment="A",baseline=["W"])
  print(k,[(e.inference,e.supplies_inference) for e in r.estimates.values()])
 except Exception as e:print(type(e).__name__,str(e)[:180])
