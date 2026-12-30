import numpy as np
from scipy.optimize import brentq
from scipy.special import expit
s=np.array([1.,-1.,1.,-1.])
w=np.array([1.,1.,-1.,-1.])
u=(w>0)*(1+s/2)
t=brentq(lambda x:u@(s/2+.5-expit(u*x)),0,10)
p=expit(t*u)
y=.1*w
print(t.round(5) if hasattr(t,'round') else round(t,5),p.round(5))
for g in [p,np.full(4,.5)]:
    h=np.where(s>0,1/g,-1/(1-g))
    print(round(h@y/4,5))
    for both in [False,True]:
        X=np.c_[h,s,np.ones(4)] if both else h[:,None]
        b=np.linalg.lstsq(X,y,rcond=None)[0]
        print(round(b[0]*np.mean(1/g+1/(1-g))+(2*b[1] if both else 0),5),
              round(abs(X.T@(y-X@b)).max(),6))
