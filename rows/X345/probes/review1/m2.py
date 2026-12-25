import warnings,numpy as np,pandas as pd
warnings.filterwarnings("ignore")
from sklearn.linear_model import LinearRegression as Lin, LogisticRegression as Log
from cleverly.estimators import MediationTMLE,AdaptiveIPTW
import cleverly.estimators.iptw as ip
from cleverly.inference.influence import CONSTANT_ARM_CELL_STATUS
from dataclasses import replace
from cleverly.data.mediation_data import MediationData
rng=np.random.default_rng(5); n=1500
W=rng.normal(size=n);V=rng.binomial(1,.5,n);A=rng.binomial(1,.5,n);M=rng.binomial(1,.3+.3*A)
Y=np.where(A==1,rng.gamma(2,2.5,n),0.)
d=pd.DataFrame(dict(W=W,V=V,A=A,M=M,Y=Y))
for alpha in ("auto",.9995):
    try:
        r=MediationTMLE(functional="natural",submodel_alpha=alpha,n_folds=2,random_state=0,outcome_learner=Lin(),q_bounds=(0,100),treatment_learner=Log(),pseudo_learner=Lin()).fit(MediationData.from_design(d,outcome="Y",treatment="A",covariates=["W"],mediators=["M"],confounder=None))
        print("mediation cost 0 alpha",alpha,{q:(e.inference,round(e.psi,4),round(e.plugin_std_error,4),e.support.label) for q,e in r.estimates.items()})
    except Exception as x: print("mediation cost 0 alpha",alpha,type(x).__name__,str(x)[:160])
