import numpy as np,pandas as pd,warnings
from cleverly.longitudinal import LTMLE,DynamicRegimen
from cleverly.interventions import JointPolicy,Shift
from cleverly.interventions.policy import joint_policy_moves,policy_moves_dose
from sklearn.linear_model import LinearRegression,LogisticRegression
warnings.simplefilter("ignore")
for delta in [0.,.1]:
 j=JointPolicy("j",components={"D":Shift(delta,cap=None)},policy_kind="known")
 d=DynamicRegimen("r",(Shift(0.,cap=None),j))
 g=np.random.default_rng(385);n=400
 a,b=g.integers(2,size=(2,n));w=g.random(n)
 f=pd.DataFrame(dict(A=a,B=b,W=w,D=g.normal(size=n),Y=np.where(a,0.,g.normal(size=n))))
 r=LTMLE({"r":d},n_folds=1,random_state=0,q_bounds=(-10,10),outcome_learner=LinearRegression(),treatment_learner=LogisticRegression()).fit(
  f,outcome="Y",treatment=[["A"],["B","D"]],continuous_treatment=["D"],baseline=["W"],time_varying=[[],[]])
 k=next(iter(r.fits.values())).steps[-1].clever!=0
 print(delta,policy_moves_dose(j),joint_policy_moves(j),r.estimate.supplies_inference,int(k.sum()),np.ptp(f.Y[k&(a==1)]),round(r.estimate.psi-f.Y.mean(),6))
