"""Replay at other bounds against a fresh fit at those bounds."""
import warnings;warnings.simplefilter('ignore')
import collections
import numpy as np,pandas as pd
from sklearn.linear_model import LogisticRegression
from cleverly.estimators import TMLE
C=collections.Counter()
for n,cf,sch in ((600,False,'pooled'),(600,True,'pooled'),(600,True,'fold')):
  for s in range(4):
    r0=np.random.default_rng([7,s,n]);x=r0.normal(size=n);a=r0.binomial(1,1/(1+np.exp(-.3*x)));y=r0.binomial(1,.3*(1+.5*a));d=pd.DataFrame(dict(X=x,A=a,Y=y))
    fit=lambda **k:TMLE(estimands=('ate',),outcome_learner=LogisticRegression(),treatment_learner=LogisticRegression(),cross_fit=cf,n_folds=5,targeting_scheme=sch,random_state=1,simultaneous=False,**k).fit(d,outcome='Y',treatment='A',covariates=['X']).single()
    r=fit()
    for b in ((1e-6,1-1e-6),(.45,.55),(.3,.7)):
        q=fit(g_bounds=b)['ate'];e=r.estimator.retarget(r.data,r.repeats[0].nuisance,estimands=('ate',),g_bounds=b,conditions=r.config.support_conditions)[0]['ate']
        ci=lambda z:getattr(z,'std_error',None)
        ok=(ci(q) is None)==(ci(e) is None) and (ci(q) is None or np.allclose([q.psi,ci(q)],[e.psi,ci(e)],rtol=1e-8,equal_nan=True))
        C[b,sch,cf,'fresh '+q.support.label,'replay '+e.support.label,'numbers equal' if ok else 'numbers differ',q.inference==e.inference]+=1
for k,v in C.items():print(v,*k)
