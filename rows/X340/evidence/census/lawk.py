import warnings; warnings.simplefilter("ignore")
import numpy as np,pandas as pd,sys
import cleverly; print(cleverly.__file__)
from sklearn.linear_model import LogisticRegression,LinearRegression
from cleverly.longitudinal import LTMLE,SDR
from cleverly.inference.influence import influence_variance
g=np.random.default_rng(1); n=3000; W=g.normal(size=n); ex=lambda x:1/(1+np.exp(-x))
A1=(g.random(n)<ex(-1.5+1.2*W)).astype(int); L=.5*W+g.normal(size=n); A2=(g.random(n)<ex(-1.5+1.2*L)).astype(int); Y=(g.random(n)<ex(-.5+.5*W+.4*L+.5*A1+.3*A2)).astype(int)
d=pd.DataFrame(dict(W=W,A1=A1,L=L,A2=A2,Y=Y,w=g.uniform(.5,1.5,n)))
P={"never":(0,0),"always":(1,1)}; C=LogisticRegression; 
for cls,folds,wt in ((LTMLE,1,None),(LTMLE,1,"w"),(LTMLE,3,None),(SDR,1,None),(SDR,3,None)):
    f=cls(P,reference="never",g_bounds=(.05,1.),n_folds=folds,outcome_learner=C(),pseudo_learner=LinearRegression(),treatment_learner=C(),simultaneous=False,random_state=1).fit(d,outcome="Y",treatment=["A1","A2"],baseline=["W"],time_varying=[[],["L"]],**({} if wt is None else dict(weights=wt)))
    for k,x in f.repeats[0].fits.items():
        w=x.obs_weights; v=x.steps[0].transform if cls is SDR else x.steps[0].value; q=0
        raw=np.zeros(n); 
        b=(x.steps[0].value if cls is LTMLE else x.steps[0].targeted)-x.psi_scaled
        for s in x.steps:
            u=x.cumulative_unbounded[:,s.time-1]; raw+=np.where(s.trained_on,(s.pseudo_outcome-s.targeted)/u,0)
        o=x.omitted_curve_scaled; print(cls.__name__,folds,wt,k,None if o is None else np.abs(x.influence_curve_scaled+o-w*(raw+b)).max())
    print({k:(round(e.bound_ratio,3),e.inference) for k,e in f.estimates.items()})
    c=f.contrast({"risk_regimen[always]":1} if False else (lambda z:z[1]-z[0]),[k for k in f.estimates if not k.startswith("ate")]); print("derived",round(c.bound_ratio,3),c.inference); r=f.estimates
