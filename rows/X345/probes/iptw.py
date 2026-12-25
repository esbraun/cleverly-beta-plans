import warnings,numpy as np,pandas as pd
warnings.filterwarnings("ignore")
from sklearn.linear_model import LinearRegression as Lin, LogisticRegression as Log
from cleverly.estimators import AdaptiveIPTW
rng=np.random.default_rng(0);n=1000
for kind in ("cost0","cost5","binary"):
    W=rng.normal(size=n);A=rng.binomial(1,.5,n);c0=5. if kind=="cost5" else 0.
    Y=np.where(A==1,rng.binomial(1,.3,n) if kind=="binary" else rng.gamma(2,2.5,n),c0)
    try:
        r=AdaptiveIPTW(treatment_learner=Log(),reduced_outcome_learner=Lin(),cross_fit=False,random_state=0,simultaneous=False,estimands=["ey1","ey0","ate"],**({} if kind=="binary" else {})).fit(pd.DataFrame(dict(W=W,A=A,Y=Y)),outcome="Y",treatment="A",covariates=["W"],treatment_probabilities=np.full((n,2),.5)).single()
        for k,e in r.estimates.items(): print(kind,k,e.inference,round(e.psi,3),round(e.plugin_std_error,4),e.support.label)
    except Exception as x: print(kind,type(x).__name__,str(x)[:300])
