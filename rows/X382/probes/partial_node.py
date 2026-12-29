import warnings,numpy as np,pandas as pd; warnings.simplefilter("ignore")
from cleverly.longitudinal import LTMLE,SDR
from sklearn.linear_model import LogisticRegression,LinearRegression
g=np.random.default_rng(0);n=600
W=g.integers(0,2,n);A=g.integers(0,2,n);wt=np.ones(n);z=g.random(n)<.2;wt[z]=0
Y1=(g.random(n)<.2).astype(float)
Y2=np.maximum(Y1,(A==0)&(g.random(n)<.2)); i=np.flatnonzero(z&(A==1)&(Y1==0))[:5]; Y2[i]=1
d=pd.DataFrame(dict(W=W,A=A,wt=wt,Y1=Y1,Y2=Y2))
for cls in(LTMLE,SDR):
    for x in(d,d[d.wt>0].reset_index(drop=True)):
        r=cls({"a":1,"b":0},reference="b",n_folds=1,random_state=0,outcome_learner=LogisticRegression(),treatment_learner=LogisticRegression(),pseudo_learner=LinearRegression(),horizons=[2],simultaneous=False).fit(x,outcome=["Y1","Y2"],treatment="A",baseline=["W"],weights="wt")
        e=r.estimates["risk_regimen[a @ t=2]"]; print(cls.__name__,len(x),"%.6g"%e.psi,e.inference,"%.4g"%e.plugin_std_error,e.node is not None)
