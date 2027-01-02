import warnings
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from cleverly.estimators import TMLE
from cleverly.estimators.serialize import loads,dumps
from cleverly.inference.cluster import influence_variance as var
from cleverly.validation import refute
from cleverly.learners.crossfit import Folds
from unittest.mock import patch
s=74360781
r=np.random.default_rng(s)
n=360
w=r.normal(size=n)
a=r.binomial(1,.5,n)
d=pd.DataFrame(dict(A=a,W=w,Y=r.binomial(1,1/(1+np.exp(-w-a))),wt=1.))
lr=LogisticRegression(C=np.inf,tol=1e-10,max_iter=500)
def fit(x,reps=1):
    kw=dict(cross_fit=reps>1,n_folds=5,repeats=reps,random_state=s,
            simultaneous=False,treatment_learner=lr,outcome_learner=lr)
    return TMLE(**kw).fit(x,treatment='A',outcome='Y',weights='wt',covariates=['W']).single()
warnings.simplefilter('ignore')
for test in ['base','pad','scale','reverse','family','constant','constant+','arm','overlap','repeat','repeat+']:
    x=d.copy()
    if test.startswith('constant'): x.Y=1
    t=d.iloc[:60].copy().assign(wt=0.)
    if test=='family': t.Y=7
    if test=='arm': t.A=2
    if test=='overlap': t.W=300
    if test not in ('base','constant','repeat'): x=pd.concat([x,t],ignore_index=True)
    if test=='scale': x.wt*=7
    if test=='reverse': x=x.iloc[::-1]
    try:
        z=fit(x,3 if test.startswith('repeat') else 1)
        e=z['ate']
        print(test,e.psi,e.plugin_std_error,e.inference,z.data.family)
        assert loads(dumps(z))['ate'].psi==e.psi
        if test in ('base','pad'):
            print(refute(z,tests=('random_common_cause',),sample_limit=160,
                         n_replicates=3,random_state=s).sample)
    except Exception as err: print(test,type(err).__name__,str(err)[:150])
for m in (2,3,10,100):
    x=np.arange(m,dtype=float)
    y=np.r_[x*2,np.zeros(m)]
    print(m,var(x),var(y),var(y[:m]/2))
def fixed(self,data,seed=None):
    j=np.random.default_rng(seed).permutation(n)%5
    return Folds(np.r_[j,np.zeros(data.n-n,dtype=int)],5)
with patch.object(TMLE,'_folds',fixed):
    for x in [d,pd.concat([d,d[:60].assign(wt=0.)],ignore_index=True)]:
        z=fit(x,3)
        print('fixed',z['ate'].psi,z['ate'].plugin_std_error)
        for nu in z.nuisances:
            est,_=z.estimator.retarget(z.data,nu,estimands=z.config.estimands)
            print('retarget',est['ate'].psi)
