import warnings; warnings.filterwarnings("ignore")
import numpy as np
from sklearn.linear_model import LogisticRegression, LinearRegression
from cleverly.data.causal_data import CausalData
from cleverly.estimators.tmle import TMLE
rng=np.random.default_rng(1)
J=7; m=30; n=J*m
cl=np.repeat(np.arange(J),m)
W=rng.normal(size=(n,2))+rng.normal(size=J)[cl][:,None]
A=rng.binomial(1,1/(1+np.exp(-0.5*W[:,0])))
Y=W[:,0]+A+rng.normal(size=n)
w=rng.uniform(0.5,2,size=n)
def fit(Y,A,W,w,cl,g):
    d=CausalData.from_arrays(Y,A,W,weights=w,id=cl)
    est=TMLE(outcome_learner=LinearRegression(),treatment_learner=g,cross_fit=False)
    r=est.fit(d).single()
    return r.estimates["ate"].psi
for name,g in (("LogisticRegression() default C=1",LogisticRegression(max_iter=1000)),("LogisticRegression(C=inf)",LogisticRegression(C=np.inf,max_iter=1000))):
    keep=cl!=0
    a=fit(Y[keep],A[keep],W[keep],w[keep],cl[keep],g)
    wz=np.where(keep,w*J/(J-1),0.0)
    b=fit(Y,A,W,wz,cl,g)
    print(name,"deletion",repr(a),"zero-weight",repr(b),"rel diff",abs(a-b)/abs(a))
