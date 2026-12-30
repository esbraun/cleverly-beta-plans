import warnings,numpy as np,pandas as pd
from cleverly.longitudinal import LTMLE,SDR
from sklearn.linear_model import LinearRegression,LogisticRegression
warnings.filterwarnings("ignore")
g=np.random.default_rng(345)
n=1200
a,b=g.integers(2,size=(2,n))
x=g.random(n);y=(x<.15)&(a==0);z=x>.85
u=g.random(n)
for comp in [False,True]:
 dead=y|(z&comp)
 f=pd.DataFrame(dict(A=a,B=np.where(dead,np.nan,b),Y1=y.astype(int),Y2=np.where(dead,np.nan,u<.2),Z1=z.astype(int),Z2=np.where(dead,np.nan,u>.8),W=g.normal(size=n)))
 for cls in [LTMLE,SDR]:
  try:
   r=cls({"yes":1,"no":0},reference="no",outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(),random_state=0,n_folds=2,repeats=2).fit(f,outcome={"x":["Y1","Y2"],"z":["Z1","Z2"]} if comp else ["Y1","Y2"],treatment=["A","B"],baseline=["W"],time_varying=[[],[]])
   print(comp,cls.__name__,[(k,e.inference) for k,e in r.estimates.items()])
   for vs in [None,"no"]:
    h=r.rmst("yes",2,versus=vs)
    print(vs,h.inference)
  except Exception as e:print(str(e)[:240])
