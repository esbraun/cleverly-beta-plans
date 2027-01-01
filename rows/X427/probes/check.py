"""Use the row witness generator with a separate, fixed probe stream."""
import warnings
import time
import cleverly
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from cleverly.estimators import TMLE

def one(seed,n=300,pt=.03,clusters=300,**kw):
    rng=np.random.default_rng([427190731,seed,51,73])
    x=rng.normal(size=n)
    a=rng.binomial(1,pt,n)
    y=rng.binomial(1,1/(1+np.exp(-.3*x-.4*a)))
    d=pd.DataFrame(dict(X=x,A=a,Y=y,C=np.arange(n)*clusters//n))
    m=TMLE(estimands=('ate',),outcome_learner=LogisticRegression(),
           treatment_learner=LogisticRegression(),random_state=1,simultaneous=False,**kw)
    return m.fit(d,outcome='Y',treatment='A',covariates=['X'],
                 **({'id':'C'} if clusters<n else {})).single()

def re(r):
    return r.estimator.retarget(r.data,r.repeats[0].nuisance,estimands=r.config.estimands,
                                conditions=r.config.support_conditions)[0]['ate']

def capture(f):
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter('always')
        v=f()
    return v,tuple(x.category.__name__ for x in w)

if __name__=='__main__':
    print(cleverly.__file__)
    start=time.process_time()
    for pt,cv,c in [(.03,False,300),(.03,True,300),(.5,False,300),(.5,True,300),(.5,False,8)]:
        dif=[]; ratios=[]; warn=set()
        for s in range(1,13):
            r,w=capture(lambda:one(s,pt=pt,n_folds=5,cross_fit=cv,clusters=c))
            e=r.estimates['ate']
            a,u=capture(lambda:re(r))
            warn.add((w,u))
            dif.append((e.psi!=a.psi,e.ci!=a.ci,e.support.label!=a.support.label,w!=u))
            ratios.append(np.subtract(*a.ci)/np.subtract(*e.ci))
            if s==1:
                for v in (e,a):
                    print(v.psi,v.variance,v.ci,v.inference,v.support.label,getattr(v,'cautions',()))
        print(pt,cv,c,np.sum(dif,0),np.median(ratios),warn)
    print(time.process_time()-start)
