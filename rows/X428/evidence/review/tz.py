import sys,warnings; warnings.simplefilter("ignore")
P="/home/user/plans-x399/rows"; sys.path[:0]=[f"{P}/X428/independent-plan-review"]
import clus
from cleverly.sensitivity.missingness import missingness_tilt
for nm in ("few","extrap"):
  for i in range(3):
    d,cov,t0,o=clus.draw(nm,i); mk=clus.c.ix
    f=clus.c.TMLE(outcome_learner=mk(),treatment_learner=clus.LR(),missingness_learner=mk(),cross_fit=False,simultaneous=False,random_state=i,estimands=("par","paf","ey0")).fit(d,outcome="Y",treatment="A",delta="R",covariates=cov,id="Z").single()
    F=missingness_tilt(f,[0.,1e-9]).to_frame()
    print(nm,i,[(k,f[k].std_error,*F[F.estimand==k].std_err.round(6)) for k in ("par","paf")])
