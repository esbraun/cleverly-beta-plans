import warnings; warnings.simplefilter("ignore")
import sys; sys.path.insert(0,'/home/user/cleverly-tmle')
import tests.unit.test_settings_ownership as S; globals().update(vars(S))
from cleverly.estimators import CTMLE
c=LogisticRegression(); a=np.empty(2,object); a[0]=c; a[1]=LogisticRegression(C=.1)
try:
    e=CTMLE(estimands=("ate",),candidates=a,outcome_learner=Ridge(),random_state=0,strategy="discrete")
    r=e.fit(FRAME,**ROLES).single(); k=r.estimator.treatment_candidates; print(type(k),k[0] is c)
except Exception as x: print(type(x),str(x)[:300])
