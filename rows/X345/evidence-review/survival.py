import warnings,numpy as np,pandas as pd
from cleverly.longitudinal import LTMLE
from cleverly.longitudinal.sequential import constant_nodes,boundary_cells
from sklearn.linear_model import LinearRegression,LogisticRegression
warnings.filterwarnings("ignore")
g=np.random.default_rng(99)
def fit(f):
 r=LTMLE({"yes":1},outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(),random_state=0,n_folds=1).fit(f,outcome=["Y1","Y2"],treatment=["A","B"],baseline=["W"],weights="wt",time_varying=[[],[]])
 t=next(v for v in r.fits.values() if v.horizon==2)
 e=next(v for k,v in r.estimates.items() if "t=2" in k)
 return constant_nodes(t),len(boundary_cells(t)),t.steps[-1].fluctuation.rooted,e.inference,e.psi,e.plugin_std_error,e.supplies_inference
hits=total=0
for j in range(100):
 n=400
 a,b=g.binomial(1,.5,(2,n))
 y=g.binomial(1,.2,n)
 z=g.binomial(1,.01,n).astype(float)
 z[y==1]=np.nan
 i=np.flatnonzero(a*b*(y==0)*(z==1))
 if len(i)!=1:continue
 f=pd.DataFrame(dict(A=a,B=np.where(y,np.nan,b),Y1=y,Y2=z,W=g.normal(size=n),wt=1.))
 f.loc[i,"wt"]=0
 total+=1; current=fit(f)
 drop=fit(f.drop(i))
 if hits==0:print(current,drop)
 hits+=int(not current[-1] and drop[-1])
print(total,hits)
