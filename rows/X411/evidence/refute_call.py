import warnings; warnings.filterwarnings("ignore")
import numpy as np,pandas as pd,time
from sklearn.linear_model import LogisticRegression
from cleverly import ATE, CausalStudy, PointTreatment
from cleverly.validation import BernoulliAdjustmentOutcome
r=np.random.default_rng(3); n=1000
W=r.normal(size=(n,2)); A=(r.uniform(size=n)<.06).astype(int); Y=(r.uniform(size=n)<np.where(A==1,.06,.10)).astype(float)
d=pd.DataFrame(W,columns=["x","y"]); d["A"]=A; d["Y"]=Y
print("treated",A.sum(),"events among treated",Y[A==1].sum())
LR=LogisticRegression(C=np.inf)
st=CausalStudy(d,design=PointTreatment(outcome="Y",treatment="A",adjustment=("x","y")))
res=st.identify(ATE(reference=0)).estimate(outcome_learner=LR,treatment_learner=LR,random_state=1)
e=res["ate"]; print(e.psi,e.ci,e.support.label,e.inference)
try:
    x=res.diagnostics.refute(tests=("plasmode",)); print(x.summary())
except Exception as ex: print("LITERAL COMMAND:",type(ex).__name__,str(ex)[:600])
t=time.time()
x=res.diagnostics.refute(tests=("plasmode",),simulated_outcome=BernoulliAdjustmentOutcome(),n_replicates=60,random_state=1); s=x.summary(); print(s); print(time.time()-t)
from cleverly.estimators import TMLE
res2=TMLE(outcome_learner=LR,treatment_learner=LR,random_state=1).fit(d,outcome="Y",treatment="A",covariates=["x","y"]).single()
try: res2.diagnostics.refute(tests=("plasmode",),simulated_outcome=BernoulliAdjustmentOutcome(),n_replicates=20)
except Exception as ex: print("TMLE.fit:",type(ex).__name__,str(ex)[:400])
