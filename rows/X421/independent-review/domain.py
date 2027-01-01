"""Two domains of one clustered sample, each fitted with weight 0 outside it: the difference needs both curves on the same rows."""
import warnings; warnings.simplefilter('ignore')
import numpy as np,pandas as pd
from sklearn.linear_model import LinearRegression,LogisticRegression as LR
from cleverly.estimators import TMLE
from cleverly.msm import MSM
from cleverly.interventions import Shift
def draw(seed,G=100,m=8):
    r=np.random.default_rng(seed); g=np.repeat(np.arange(G),m); u=r.normal(size=G)[g]; w=r.normal(size=G*m); dom=np.tile([0,1],G*m//2)
    a=2+.5*w+r.normal(size=G*m); return pd.DataFrame(dict(Y=.4*a+w+u+r.normal(size=G*m),A=a,W=w,g=g,dom=dom))
def one(d,k):
    x=d.assign(wt=(d.dom==k).astype(float))
    return TMLE(outcome_learner=LinearRegression(),treatment_learner=LR(C=np.inf,max_iter=2000),cross_fit=False,simultaneous=False,random_state=0,policies=[Shift(.5,cap=8.)]).fit(x,outcome='Y',treatment='A',covariates=['W'],weights='wt',id='g',treatment_kind='continuous').single()
D=[];S=[];N=[]
for seed in range(25):
    d=draw(seed); a,b=one(d,0),one(d,1); k=next(iter(a.estimates)); x,y=a.estimates[k],b.estimates[k]
    c=np.asarray(x.influence_curve)-np.asarray(y.influence_curve); n=len(d); t=np.bincount(d.g,c)
    D.append(x.psi-y.psi); S.append(np.sqrt(np.sum(t**2))/n); N.append(np.hypot(x.std_error,y.std_error))
print('curve length',len(x.influence_curve),'rows',n,'| sd of the difference over 25 draws %.4f'%np.std(D,ddof=1),'| SE from aligned curves %.4f'%np.mean(S),'| SE as if independent %.4f'%np.mean(N))
