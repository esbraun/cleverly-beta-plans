import time, warnings, numpy as np
warnings.filterwarnings("ignore")
from cleverly.estimators import TMLE
from tests.studies import canonical_ctmle_sequences as S
d=[]
for r in range(0,8):
    t=time.time()
    frame,truth=S.draw_scenario("binary_learners",2000,r)
    res=S.fit_cleverly(frame,"binary_learners",r)
    sel=res.extra["ctmle"]
    tm=TMLE(outcome_learner=S._logistic(),treatment_learner=S._logistic(),cross_fit=False,estimands=("ate",),g_bounds=S.G_BOUNDS,random_state=0).fit(frame,outcome="Y",treatment="A",covariates=list(S.COVARIATES)).single()["ate"]
    d.append(res["ate"].psi-tm.psi)
    print(r,"sel",sel.selected,"of",len(sel.labels),"diff vs TMLE %.2e (%.3f SD)"%(d[-1],d[-1]/0.0201),"%.1fs"%(time.time()-t),flush=True)
