import time, warnings, numpy as np
warnings.filterwarnings("ignore")
from sklearn.linear_model import LogisticRegression
from cleverly.estimators import TMLE
from tests.studies import canonical_ctmle_sequences as S
out=[]
for r in range(1000,1008):
    t=time.time()
    frame,truth=S.draw_scenario("binary_lasso",2000,r)
    res=S.fit_cleverly(frame,"binary_lasso",r)
    sel=res.extra["ctmle"]
    tm=TMLE(outcome_learner=S._logistic(),treatment_learner=S._logistic(),cross_fit=False,estimands=("ate",),g_bounds=S.G_BOUNDS,random_state=0).fit(frame,outcome="Y",treatment="A",covariates=list(S.COVARIATES)).single()["ate"]
    out.append((res["ate"].psi, tm.psi, sel.selected, sel.final, res["ate"].psi - tm.psi))
    print(r, "sel",sel.selected,"final",sel.final,"ctmle %.5f tmle %.5f diff %.2e"%(res["ate"].psi,tm.psi,res["ate"].psi-tm.psi),"cv_risk spread %.2e"%(np.nanmax(sel.cv_risk)-np.nanmin(sel.cv_risk)),"%.1fs"%(time.time()-t), flush=True)
d=np.array([o[4] for o in out]); print("diff sd / est sd(0.0201):", d.std(ddof=1)/0.0201, "mean", d.mean()/0.0201)
