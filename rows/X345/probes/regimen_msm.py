import warnings,numpy as np,pandas as pd
warnings.filterwarnings("ignore")
from sklearn.linear_model import LinearRegression as Lin, LogisticRegression as Log
from cleverly.longitudinal import LTMLE
from cleverly.msm import MSM
rng=np.random.default_rng(0);n=1500
W=rng.normal(size=n);A1=rng.binomial(1,.5,n);L1=.3*A1+rng.normal(size=n);A2=np.where(rng.random(n)<.85,A1,1-A1);a=A1+A2
for const in (0.,5.):
    Y=np.where(a==0,const,rng.gamma(2,2.5,n)); d=pd.DataFrame(dict(W=W,A1=A1,L1=L1,A2=A2,Y=Y))
    def des(regimen=None,*x,**k): raise SystemExit
    import cleverly.msm as M
    from tests.unit._capability_sweep_support import _duration_design
    try:
        r=LTMLE({"always":1,"never":0},msm=MSM(design=_duration_design,terms=("(intercept)","duration"),design_kind="known"),outcome_learner=Lin(),treatment_learner=Log(),random_state=1,n_folds=2,q_bounds=(0,100)).fit(d,outcome="Y",treatment=["A1","A2"],baseline=["W"],time_varying=[[],["L1"]])
        print(const,{q:(e.inference,round(e.psi,2),round(e.plugin_std_error,3)) for q,e in r.estimates.items()})
    except Exception as x: print(const,type(x).__name__,str(x)[:300])
