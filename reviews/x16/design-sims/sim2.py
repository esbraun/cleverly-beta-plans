import numpy as np, warnings
warnings.filterwarnings("ignore")
from sklearn.dummy import DummyRegressor
from sklearn.linear_model import LogisticRegression
from cleverly.estimators import TMLE
from tests.studies import ctmle_sequence_properties as P, bounded_cv_laws as B
from tests.studies.canonical_ctmle_sequences import G_BOUNDS
law=P.outcome_correct_dgp()
truth=law.truth()["ate"]
N=200_000
frame,_=law.sample(N,seed=777,backend="pandas")
cov=list(law.covariate_names)
def fit(q,g):
    r=TMLE(outcome_learner=q,treatment_learner=g,cross_fit=False,estimands=("ate",),g_bounds=G_BOUNDS,q_bounds=B.Q_BOUNDS,random_state=0).fit(frame,outcome="Y",treatment="A",covariates=cov).single()["ate"]
    return r.psi, r.std_error*np.sqrt(N/700)
for name,q,g in [("dummyQ+maintermsG",DummyRegressor(),LogisticRegression(max_iter=1000)),
                 ("dummyQ+interceptG",DummyRegressor(),DummyRegressor() ),]:
    try:
        psi,sd=fit(q,g); print(name,"std bias at n=700: %.3f"%((psi-truth)/sd), psi, truth)
    except Exception as e: print(name,"err",e)
# the instrument law selector law: standardized bias of unadjusted at 1500
