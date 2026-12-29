import numpy as np, pandas as pd, warnings
from unittest.mock import patch
from scipy.special import expit
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from cleverly.learners import parametric as p,SuperLearner
from cleverly.exceptions import DataError
from cleverly.estimators import TMLE
g=np.random.default_rng(0)
x=g.normal(size=400)
q=expit(x)
a=g.binomial(1,q)
df=pd.DataFrame(dict(Q=q,A=a,Y=g.binomial(1,expit(x+a))))
real=p.logistic_newton
def solver(z,y,w,**kw):
    global calls
    calls+=1
    if calls==target:
        try: raise DataError('forced exhaustion')
        except DataError:
            if not recover: raise
            m=np.average(z[:,1],weights=w)
            b,d=real(np.vander(z[:,1]-m,4,increasing=True),y,w,**kw)
            P=np.polynomial.Polynomial
            return P(b)(P([-m,1])).coef,d
    return real(z,y,w,**kw)
with patch.object(p,'logistic_newton',solver):
    for recover in (False,True):
        calls,target=0,1
        sl=SuperLearner([('null',DummyClassifier()),('poly',p.ParametricMechanism())],task='classification',meta_learner='discrete',n_folds=3,random_state=0).fit(q[:,None],a)
        print(recover,calls,sl.diagnostics_,sl.predict(q[:1,None]).item())
        calls,target=0,2
        r=TMLE(estimands=('ate',),cross_fit=False,simultaneous=False,n_bootstrap=10,n_jobs=1,random_state=0,outcome_learner=LogisticRegression(),treatment_learner=p.ParametricMechanism()).fit(df,outcome='Y',treatment='A',covariates=['Q']).single()
        print(recover,calls,r['ate'].psi,r.bootstrap.n_failed,r['ate'].bootstrap.ci,r['ate'].bootstrap.draws[0])
