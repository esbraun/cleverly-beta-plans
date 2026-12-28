"""The corrected dose count (fix.patch): recorded columns, label and limits of dose fits. Run on main and on the patch."""
import os, sys, warnings
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ[k]="1"
warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression as LR
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures as PF
from cleverly.estimators import TMLE
from cleverly.interventions import Shift
from cleverly.sensitivity.omitted_variable import omitted_variable_bounds
def lr(k=1):
    m=LR(C=1e8,max_iter=3000,solver="newton-cholesky"); return m if k==1 else make_pipeline(PF(k,interaction_only=True,include_bias=False),m)
for n,p,J,o,g in ((2000,2,4,2,2),(2000,2,4,1,1),(2000,2,13,1,2),(2000,2,13,1,1),(2000,2,13,2,2),(20000,6,4,3,1),(20000,6,4,1,2),(20000,6,4,2,1),(20000,6,13,1,2),(2000,2,0,1,1)):
    r=np.random.default_rng([344,n,p,J]); W=r.integers(2,size=(n,p)).astype(float)
    A=np.linspace(0,3,J)[r.integers(J,size=n)] if J else r.uniform(0,3,n)
    Y=r.binomial(1,1/(1+np.exp(.6-.4*A-.3*W[:,0])))
    f=pd.DataFrame(W,columns=[f"W{i}" for i in range(p)]).assign(A=A,Y=Y.astype(float))
    res=TMLE(outcome_learner=lr(o),treatment_learner=lr(g),cross_fit=False,simultaneous=False,g_bounds=(.01,.99),random_state=0,density_bins=max(J,4),
      policies=[Shift(0.,cap=3.,name="natural course"),Shift(1.,cap=3.,name="+1")]).fit(f,outcome="Y",treatment="A",covariates=list(f)[:p],**({"dose_atoms":tuple(np.linspace(0,3,J))} if J else {})).single()
    try:
        b=omitted_variable_bounds(res,"ey_policy[+1]",cf_y=.3,cf_d=.2,level=.95); out=(float(b.ci_lower).hex(),float(b.ci_upper).hex(),b.limit_reading.licensed)
    except Exception as e: out=(type(e).__name__,float(res["ey_policy[+1]"].psi).hex())
    print(f"n={n} p={p} atoms={J} outcome degree {o} mechanism degree {g}: columns {res.config.fitted_columns}",*out)
