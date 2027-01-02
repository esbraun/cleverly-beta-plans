import sys
from replay2 import *
from cleverly.estimators import TMLE
from scipy.special import expit
import pandas as pd
warnings.simplefilter('ignore')
from tests.unit.test_policy_ratio_interval import _lr
G=[(1,.1),(.5,.5),(1,-.5),(1,-.99)]
import importlib; X=importlib.import_module('tests.studies.x441')
for j in (5,6):
    R=[]
    for i in range(int(sys.argv[1]),160,4):
        rng=np.random.default_rng([5511,j,i]);n=2000
        w,v,z=rng.normal(size=(3,n));a=rng.binomial(1,expit(-.3+(.9 if j==6 else .4)*w-.3*z));r=rng.binomial(1,expit((.9+.8*v if j==6 else 1.6+.3*v)-.3*a));y=rng.binomial(1,expit(-3.2+.6*w+.4*v+.5*a))
        d=pd.DataFrame(dict(W=w,V=v,T=z,A=a,R=r,Y=np.where(r,y,np.nan)))
        f=TMLE(outcome_learner=_lr(),treatment_learner=_lr(),missingness_learner=_lr(),cross_fit=False,simultaneous=False,estimands=('ey0','ey1','ate')).fit(d,outcome='Y',treatment='A',covariates=['W','V','T'],delta='R').single()
        row=[]
        for g in G:
            g=list(map(float,g));A=calc(f,g,np.zeros((5,2)),np.zeros(n,int));a0=hand(f,g).variance
            row+=[((a0+A[0])/a0)**.5,((a0+A[2])/a0)**.5]
        R.append(row)
    np.save(f'pr{j}_{sys.argv[1]}.npy',R)
