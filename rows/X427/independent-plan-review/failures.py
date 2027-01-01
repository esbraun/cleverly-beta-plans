"""Balanced arms, rare events or wide bounds: does a solve that failed for a reason other than the cap read supported?"""
import warnings;warnings.simplefilter('ignore')
import sys,collections
import numpy as np,pandas as pd
from sklearn.linear_model import LogisticRegression
from cleverly.estimators import TMLE
C=collections.Counter();ex={}
tgt=sys.argv[1]
for n,ev,slope in ((600,.3,.3),(600,.03,.3),(1500,.01,.3),(600,.3,1.)):
  for cf,sch in ((False,'pooled'),(True,'pooled'),(True,'fold')):
    for s in range(3 if tgt=='iterative' else 1):
        r0=np.random.default_rng([7,s,n]);x=r0.normal(size=n);a=r0.binomial(1,1/(1+np.exp(-slope*x)));y=r0.binomial(1,ev*(1+.5*a))
        try:r=TMLE(estimands=('ate',),outcome_learner=LogisticRegression(),treatment_learner=LogisticRegression(),cross_fit=cf,n_folds=5,targeting=tgt,targeting_scheme=sch,random_state=1,simultaneous=False).fit(pd.DataFrame(dict(X=x,A=a,Y=y)),outcome='Y',treatment='A',covariates=['X']).single()
        except Exception as e: C['fit',type(e).__name__,str(e)[:70]]+=1;continue
        for b in (None,(1e-6,1-1e-6),(.45,.55)):
          for cond in ('fit','none'):
            for est in (('ate',),('ate','att')):
                kw={} if cond=='none' else dict(conditions=r.config.support_conditions)
                try:o,f=r.estimator.retarget(r.data,r.repeats[0].nuisance,estimands=est,g_bounds=b,**kw)
                except Exception as e: C['ret',type(e).__name__,str(e)[:60]]+=1;continue
                bad=sorted({str(getattr(z,'failure','fold')) for g in f.values() for z in (g,*(g.folds or ())) if not z.converged})
                lab=o['ate'].support.label
                C[cond,str(bad),'fit '+r['ate'].support.label,'replay '+lab]+=1
                if bad and lab=='supported': ex.setdefault((cond,str(bad)),(n,ev,sch,cf,s,b,est))
for k,v in C.items():print(v,k)
print(ex)
