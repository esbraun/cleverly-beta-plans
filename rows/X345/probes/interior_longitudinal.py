import warnings,numpy as np,pandas as pd,sys
warnings.filterwarnings("ignore")
from sklearn.linear_model import LinearRegression as Lin, LogisticRegression as Log
from cleverly.longitudinal import LTMLE
import cleverly.longitudinal as L
from cleverly.inference.influence import supplies_inference
rng=np.random.default_rng(0);n=1500
W=rng.normal(size=n);A1=rng.binomial(1,.5,n);L1=.3*A1+rng.normal(size=n);A2=np.where(rng.random(n)<.85,A1,1-A1);a=A1+A2
for const in (0.,5.):
    Y=np.where(a==0,const,rng.gamma(2,2.5,n)); d=pd.DataFrame(dict(W=W,A1=A1,L1=L1,A2=A2,Y=Y))
    f=dict(outcome="Y",treatment=["A1","A2"],baseline=["W"],time_varying=[[],["L1"]])
    k=dict(outcome_learner=Lin(),treatment_learner=Log(),random_state=1,n_folds=2,q_bounds=(0,100))
    for nm in ("LTMLE","SDR","SequentialGFormula","IPW"):
        C=getattr(L,nm,None)
        if C is None: print(nm,"absent"); continue
        try:
            r=C({"always":1,"never":0},reference="never",**k).fit(d,**f)
            print(const,nm,{q:(e.inference,round(e.psi,2),round(e.plugin_std_error,3)) for q,e in r.estimates.items()})
        except Exception as x: print(const,nm,type(x).__name__,str(x)[:200])
print([x for x in dir(L) if x[0].isupper()][:60])
