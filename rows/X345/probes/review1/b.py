import warnings,numpy as np,pandas as pd
warnings.filterwarnings("ignore")
from sklearn.linear_model import LinearRegression as Lin, LogisticRegression as Log
from cleverly.longitudinal import LTMLE
import cleverly.longitudinal as L
print([x for x in dir(L) if x[0].isupper()])
rng=np.random.default_rng(0);n=1500
W=rng.normal(size=n);A1=rng.binomial(1,.5,n);L1=.3*A1+rng.normal(size=n);A2=np.where(rng.random(n)<.85,A1,1-A1);a=A1+A2
f=dict(outcome="Y",treatment=["A1","A2"],baseline=["W"],time_varying=[[],["L1"]])
def sh(tag,fn):
    try:
        r=fn(); print(tag,{q:(e.inference,round(e.psi,2),round(e.plugin_std_error,3),e.support.label) for q,e in r.estimates.items()})
    except Exception as x: print(tag,type(x).__name__,str(x)[:300])
for kind,const in (("cost",5.),("cost",0.),("yesno",0.)):
    y=rng.gamma(2,2.5,n) if kind=="cost" else rng.binomial(1,.4,n)
    d=pd.DataFrame(dict(W=W,A1=A1,L1=L1,A2=A2,Y=np.where(a==0,const,y)))
    k=dict(outcome_learner=Lin() if kind=="cost" else Log(),treatment_learner=Log(),random_state=1,n_folds=2)
    if kind=="cost": k["q_bounds"]=(0,100)
    sh((kind,const,"LTMLE"),lambda:LTMLE({"always":1,"never":0},reference="never",**k).fit(d,**f))
    w=np.ones(n); i=np.flatnonzero(a==0)[0]; w[i]=0; d2=d.copy(); d2.loc[i,"Y"]=1.; d2["w"]=w
    sh((kind,const,"LTMLE zero-weight row varies"),lambda:LTMLE({"always":1,"never":0},reference="never",**k).fit(d2,weights="w",**f))
