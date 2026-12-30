import numpy as np,pandas as pd,warnings
from cleverly.longitudinal import LTMLE,IPSI,DynamicRegimen
from cleverly.estimators import TMLE
from cleverly.interventions import Incremental,Stochastic,ModifiedPolicy,Shift
from sklearn.linear_model import LinearRegression,LogisticRegression
import importlib
m=importlib.import_module('cleverly.estimators.tmle')
warnings.simplefilter("ignore")
old=m._arms_read_by_code
def check(*args,**kw):
 p=kw.get('policies')
 if p is not None:
  print("point moved maps",np.sum(np.any(p.component_codes[:,0,:]!=[0,1],axis=1)),end=" ")
 return old(*args,**kw)
m._arms_read_by_code=check
g=np.random.default_rng(392); n=500
a=g.integers(2,size=n); w=g.random(n); w[0]=2; a[0]=0
kw=dict(outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(),random_state=0,q_bounds=(-10,10))
for miss in (0,1):
 y=np.where(a,0.,g.normal(size=n)); c=np.ones(n)
 if miss: c[:40]=0; y[:40]=np.nan
 f=pd.DataFrame(dict(A=a,W=w,Y=y,C=c))
 for j,node in enumerate([ModifiedPolicy('p',apply=fn,policy_kind="known") for fn in
  [lambda a,h:a,lambda a,h:np.where(h['W']>1,0,a),lambda a,h:np.where(h['W']>1,1-a,a)]]+
  [Incremental({0:2.,1:2.}),Incremental(2.),Stochastic(lambda h:np.full((len(h["W"]),2),.5),"s",density_kind="known")]):
  try:
   settings=dict(policies=[node]) if j<3 else dict(incremental=[node]) if j<5 else dict(interventions=[node])
   pt=TMLE(**settings,cross_fit=False,missingness_learner=LogisticRegression(),**kw).fit(
    f,outcome='Y',treatment='A',covariates=['W'],delta='C' if miss else None,
    treatment_probabilities=np.full((n,2),.5) if j==5 else None).single()
   cl=IPSI if j in (3,4) else LTMLE
   r=cl({"r":node if j!=5 else DynamicRegimen("r",(node,))},n_folds=1,censoring_learner=LogisticRegression(),**kw).fit(
    f,outcome='Y',treatment=['A'],baseline=['W'],time_varying=[[]],censoring=['C'] if miss else None,
    treatment_probabilities=np.full((n,1),.5) if j==5 else None)
   plan=r.repeats[0].replay_recipe.plans[0]
   changed=sum(np.any(x!=[0,1],axis=1).sum() for p,x in plan.mtp_assignments[0] if p>0) if j<3 else (len(set(plan.node_factors[0]))>1 if j<5 else True)
   step=next(iter(r.fits.values())).steps[0]
   print(miss,j,changed,np.sum((step.clever!=0)&(a==1)),[e.supplies_inference for e in pt.estimates.values()],r.estimate.supplies_inference)
  except Exception as e: print(miss,j,type(e).__name__,str(e)[:150])
for order in (1,-1):
 f=pd.DataFrame(dict(A=a,B=g.integers(2,size=n),W=w,Y=np.where(a,0.,g.normal(size=n))))
 d=DynamicRegimen("r",(Shift(0.,cap=None),1)[::order])
 r=LTMLE({"r":d},n_folds=1,**kw).fit(f,outcome='Y',treatment=list('AB')[::order],baseline=['W'],time_varying=[[],[]])
 keep=next(iter(r.fits.values())).steps[-1].clever!=0
 print(order,r.estimate.supplies_inference,[np.ptp(f.Y[keep&(f[k]==1)])==0 for k in list('AB')[::order]])
