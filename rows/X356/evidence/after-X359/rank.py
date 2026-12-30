"""Which ordinary modifiers the projection's rank rule refuses today (cleverly-tmle main), and whether score_check moves with the unit. TMLE projection, basis (1, V)."""
import warnings,numpy as np,pandas as pd;warnings.simplefilter("ignore")
from sklearn.linear_model import LinearRegression,LogisticRegression
from cleverly.estimators import TMLE,DRTMLE
from cleverly.effect_modification import EffectModification
from cleverly.bases import Linear,Modifiers
from cleverly.validation import score_check
r=np.random.default_rng(1);n=1000;z=r.normal(size=n);W=r.normal(size=n);A=(r.random(n)<1/(1+np.exp(-.5*z-.5*W)))*1.;Y=z+W+A*(1+z)+r.normal(size=n)
def fit(v,E=TMLE,**k):
    f=pd.DataFrame(dict(Y=Y,A=A,V=v,W=W));return E(outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(C=np.inf,max_iter=5000,tol=1e-10,solver="newton-cholesky"),cross_fit=False,simultaneous=False,random_state=0,effect_modification=EffectModification(Linear(["V"]),Modifiers(["V"]),"difference"),**k).fit(f,outcome="Y",treatment="A",covariates=["V","W"]).single()
for name,m,s in(("standardized",0,1),("age, years",50,10),("sodium, mmol/L",140,4),("temperature, C",37,.5),("temperature, F",98.2,.9),("temperature, K",310,.5),("year of birth",1950,10),("calendar year",2015,3),("gestational age, days",275,12)):
    try:
        x=fit(m+s*z);e=list(x.estimates.values());c=score_check(x);print(f"{name:24s} slope per SD {e[1].psi*s:.6f} SE {e[1].plugin_std_error*s:.6f} score_check {[bool(t.passed) for t in c.rows][:4]}",flush=True)
    except Exception as q: print(f"{name:24s} {type(q).__name__}: {str(q)[:150]}",flush=True)
