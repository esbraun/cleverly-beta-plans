import warnings
from time import process_time
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from cleverly.estimators import TMLE
from cleverly.inference import reference_quantile

start = process_time()
z = reference_quantile(.05)
for G in (12, 24, 48):
    cuts = []
    for i in range(100):
        rng = np.random.default_rng([43490732, G, i, 189])
        n = G * 20
        c = np.arange(n) // 20
        w, a, r = [rng.binomial(1, p, n) for p in (.2, .5, .8)]
        y = rng.binomial(1, .06 + .04*w + .02*a + rng.uniform(-.04,.04,G)[c])
        d = pd.DataFrame(dict(W=w,A=a,R=r,Y=np.where(r,y,np.nan),Z=c))
        lr = LogisticRegression(C=1e5)
        with warnings.catch_warnings(record=True) as ws:
            warnings.simplefilter("always")
            e = TMLE(outcome_learner=lr, treatment_learner=lr, missingness_learner=lr,
                     cross_fit=False, simultaneous=False, estimands=("ey1",)).fit(
                d,outcome="Y",treatment="A",delta="R",covariates=["W"],id="Z"
            ).single()["ey1"]
        t = reference_quantile(.05,e.effective_df)
        cut = 1-np.hypot(t*np.sqrt(e.variance),z*np.sqrt(e._added))/(t*e.std_error)
        cuts.append((e._added>0 and t>z,cut,e.effective_df))
        if cut>.05 and sum(b>.05 for _,b,_ in cuts)==1:
            print(G,i,e.psi,e.ci,e.std_error,e.interval_scale,e.effective_df,e.variance,
                  e._added,e.inference,e.support.label,sorted({x.category.__name__ for x in ws}))
    k,b,f = np.array(cuts).T
    print(G,sum(k),sum(b>.05),sum((b>.05)&(f>1)),np.percentile(b,[50,95,100]),
          process_time()-start,flush=True)
