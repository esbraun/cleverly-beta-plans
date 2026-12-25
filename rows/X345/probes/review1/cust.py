import warnings,numpy as np,pandas as pd
warnings.filterwarnings("ignore")
from sklearn.linear_model import LinearRegression as Lin, LogisticRegression as Log
from cleverly.estimators import TMLE,MediationTMLE,CTMLE
from cleverly.data.mediation_data import MediationData
from cleverly.interventions import Incremental
rng=np.random.default_rng(5); n=1500
W=rng.normal(size=n);A=rng.binomial(1,1/(1+np.exp(-.3*W)));Z=rng.binomial(1,.3+.4*A);M=rng.binomial(1,.2+.3*A+.3*Z)
Y=np.where(A==1,rng.gamma(2,2.5,n),5.)
d=pd.DataFrame(dict(W=W,A=A,Z=Z,M=M,Y=Y))
for conf in (None,"Z"):
    try:
        md=MediationData.from_design(d,outcome="Y",treatment="A",covariates=["W"],mediators=["M"],confounder=conf)
        r=MediationTMLE(functional="incremental",interventions=(Incremental(2.0),),n_folds=2,random_state=0,outcome_learner=Lin(),treatment_learner=Log(),intermediate_learner=Log(),pseudo_learner=Lin(),q_bounds=(0,100)).fit(md)
        e=r.estimates["ey_med_ipsi[natural]"]; ic=np.asarray(e.influence_curve)
        print("conf",conf,"natural psi",round(e.psi,4),"mean Y",round(Y.mean(),4),"max|IC-(Y-psi)|",float(np.abs(ic-(Y-e.psi)).max()),e.inference,round(e.plugin_std_error,4), list(r.estimates))
    except Exception as x: print(conf,type(x).__name__,str(x)[:400])
