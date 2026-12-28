"""X333 diagnostic. Run from cleverly-tmle at 0c2e4d0b: python <this file>"""
from singular_fold import *
from collections import Counter
c=Counter()
for s in range(60):
  for p,n in ((.05,300),(.02,2000)):
    f=frame(s,n,p)
    if f.groupby("A").V.sum().min()<2: continue
    for ax in ("difference","identity"):
      kw=axis(ax)
      if n==2000: f2=f
      r=TMLE(outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(C=np.inf),n_folds=5 if n==300 else 20,random_state=s,simultaneous=False,targeting_scheme="fold",q_bounds=(-10.,25.),**kw).fit(f,outcome="Y",treatment="A",covariates=["V","W"]).single()
      e=list(r.estimates.values())[-1]
      sing=not r.cv_targeting.fold_estimates
      c[(n,ax,"singular" if sing else "ok",str(e.inference),str(getattr(e.support,"status",e.support))[:40] if hasattr(e,"support") else "?")]+=1
for k,v in sorted(c.items()): print(k,v)
