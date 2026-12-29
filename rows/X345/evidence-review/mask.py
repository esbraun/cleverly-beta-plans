import warnings,numpy as np,pandas as pd
from cleverly.longitudinal import LTMLE
from cleverly.longitudinal.sequential import constant_nodes,boundary_cells
from sklearn.linear_model import LinearRegression,LogisticRegression
warnings.filterwarnings("ignore")
g=np.random.default_rng(99)
n=400
a=g.binomial(1,.5,n)
y=(1-a)*g.binomial(1,.3,n)
i=np.flatnonzero(a)[0]
f=pd.DataFrame(dict(A=a,Y=y,W=g.normal(size=n),wt=1.))
f.loc[i,"wt"]=0
for x in (0,1):
 f.loc[i,"Y"]=x
 r=LTMLE({"yes":1},outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(),random_state=0,n_folds=1).fit(f,outcome="Y",treatment=["A"],baseline=["W"],weights="wt",time_varying=[[]])
 t=r.fits["yes"]
 print(x,constant_nodes(t),len(boundary_cells(t)),t.steps[0].fluctuation.rooted,r.estimate.inference,r.estimate.psi,r.estimate.plugin_std_error)
