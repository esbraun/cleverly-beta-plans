import warnings; warnings.filterwarnings("ignore")
import numpy as np,pandas as pd,sys
from sklearn.linear_model import LogisticRegression
from cleverly import ATE, CausalStudy, PointTreatment
from cleverly.validation import BernoulliAdjustmentOutcome
r=np.random.default_rng(3); n=1000
W=r.normal(size=(n,2)); A=(r.uniform(size=n)<.06).astype(int); Y=(r.uniform(size=n)<np.where(A==1,.06,.10)).astype(float)
d=pd.DataFrame(W,columns=["x","y"]); d["A"]=A; d["Y"]=Y
LR=LogisticRegression(C=np.inf)
res=CausalStudy(d,design=PointTreatment(outcome="Y",treatment="A",adjustment=("x","y"))).identify(ATE(reference=0)).estimate(outcome_learner=LR,treatment_learner=LR,random_state=1)
p=BernoulliAdjustmentOutcome() if sys.argv[1]=="default" else BernoulliAdjustmentOutcome(intercept=-2.2,effect=-1.4,adjustment_scale=.2)
x=res.diagnostics.refute(tests=("plasmode",),simulated_outcome=p,n_replicates=400,random_state=1); print(sys.argv[1]); print("\n".join(l for l in x.summary().__str__().splitlines() if "plasmode" in l or "failed" in l.lower() or "Result" in l)); 
f=x.draws_frame("plasmode"); print(f.columns.tolist()); print(f.describe().T.iloc[:, [0,1,3,7]].to_string())
