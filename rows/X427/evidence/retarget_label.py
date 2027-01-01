"""Ordinary ATE, default options, with few treated people: the fit against a direct retarget, and who agrees."""
import warnings;warnings.simplefilter('ignore')
import numpy as np,pandas as pd
from sklearn.linear_model import LogisticRegression
from cleverly.estimators import TMLE
def one(seed,n=300,pt=.03,**kw):
    r=np.random.default_rng([3,seed]);x=r.normal(size=n);a=r.binomial(1,pt,n);y=r.binomial(1,1/(1+np.exp(-.3*x-.4*a)))
    d=pd.DataFrame(dict(X=x,A=a,Y=y,C=np.arange(n)//(n//kw.pop('clusters',n))))
    c={'id':'C'} if d.C.nunique()<n else {}
    return TMLE(estimands=('ate',),outcome_learner=LogisticRegression(),treatment_learner=LogisticRegression(),random_state=1,simultaneous=False,**kw).fit(d,outcome='Y',treatment='A',covariates=['X'],**c).single()
def re(r): return r.estimator.retarget(r.data,r.repeats[0].nuisance,estimands=r.config.estimands,conditions=r.config.support_conditions)[0]['ate']
for lab,kw in(('few treated, in sample',dict(cross_fit=False)),('few treated, 5 folds',{}),('8 clusters',dict(pt=.5,clusters=8,cross_fit=False)),('ordinary',dict(pt=.5,cross_fit=False))):
    k=u=0;ratio=[]
    for s in range(12):
        try: r=one(s,**kw);a=re(r)
        except Exception as e: err=type(e).__name__+str(e)[:80];continue
        e=r.estimates['ate'];k+=1;u+=(e.support.label!=a.support.label) and a.support.label=='supported'
        w=lambda v: np.nan if v.ci is None else v.ci[1]-v.ci[0]
        ratio.append(w(a)/w(e))
        if s==0: print(lab,(e.inference,e.ci,e.support.label),(a.inference,a.ci,a.support.label))
    print(lab,'fits',k,'supported after retarget only',u,'width ratio',np.nanmedian(ratio) if ratio else err)
