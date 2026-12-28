"""What the added variance costs a tilt with one normal covariate, known mechanism expit(slope V), equal risks: factor on the SE."""
import numpy as np
from pilot_reach import added
rng=np.random.default_rng(3)
for name,sl,od,q in(("x2, risk .30",1.,2.,.3),("x2, risk .05",1.,2.,.05),("x1.25, risk .20, slope 2",2.,1.25,.2)):
    for n in(1000,4000,16000):
        out=[];o2=[]
        for _ in range(400):
            V=rng.normal(size=n);g=1/(1+np.exp(-sl*V));A=rng.binomial(1,g);Y=rng.binomial(1,q,n).astype(float);gap=od*g/(od*g+1-g)-g
            v=np.sum((np.where(A==1,gap/g,-gap/(1-g))*(Y-q))**2)/n**2;[o.append(np.sqrt(1+(added(gap,g,np.where(A==1,Y,np.nan),n,p*(A==1))+added(-gap,1-g,np.where(A==0,Y,np.nan),n,p*(A==0)))/v)) for o,p in((out,np.where(A==1,gap/g,gap/(1-g))*(Y-q)),(o2,np.zeros(n)))]
        print("%-26s n %5d: median %.3f, 95%% point %.3f; without the discount for what the curve shows %.3f, %.3f"%(name,n,*np.quantile(out,[.5,.95]),*np.quantile(o2,[.5,.95])))
