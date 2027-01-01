"""SDR by fold-and-cell shuffle, weights x7, weight-0 rows and covariate units; public inputs only."""
import warnings; warnings.simplefilter('ignore')
import numpy as np, pandas as pd, cleverly.longitudinal as l
from sklearn.linear_model import LogisticRegression as LR
from cleverly.learners import random_partition
from tests.unit import _capability_sweep_support as s
d,_=s.make_longitudinal(n=400,seed=12); n=len(d); d['wt']=1.05+.3*(np.arange(n)%3)
def fit(x,k=5,w='wt'):
    o=s._longitudinal_settings(n_folds=k,treatment_learner=LR(C=np.inf,tol=1e-11,max_iter=5000),censoring_learner=LR(C=np.inf,tol=1e-11,max_iter=5000),outcome_learner=LR(C=np.inf,tol=1e-11,max_iter=5000))
    return l.SDR({'always':1,'never':0},reference='never',**o).fit(x,weights=w,**s.LONGITUDINAL_COLUMNS)
def gap(a,b,f=1.): return max(max(abs(a.estimates[k].psi-b.estimates[k].psi),abs(a.estimates[k].std_error*f-b.estimates[k].std_error))/a.estimates[k].std_error for k in a.estimates)
a=fit(d); fold=np.asarray(random_partition(n,5,seed=5).assignment)
P=np.arange(n)
for g in range(5): ix=np.flatnonzero(fold==g); P[ix]=ix[::-1]
print('S within folds of random_partition(seed=5)',gap(a,fit(d.iloc[P].reset_index(drop=True))))
x=d.copy(); x.wt*=7; print('W',gap(a,fit(x)))
u=d.copy()
for c in ('W1','W2','L2'): u[c]=3+8*u[c]
print('U',gap(a,fit(u)))
a1=fit(d,1); z=d.sample(60,random_state=1).copy(); z['wt']=0.; N=n+60
print('Z in sample',gap(a1,fit(pd.concat([d,z],ignore_index=True),1),np.sqrt(N*(n-1)/(n*(N-1)))))
