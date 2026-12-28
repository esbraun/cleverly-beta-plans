"""What the added variance costs a tilt with one normal covariate, known mechanism expit(slope V), equal risks: factor on the SE."""
import numpy as np
from hidden_variance import group
from pilot_reach import LR
rng=np.random.default_rng(3)
for name,sl,od,q in(("x2, risk .30",1.,2.,.3),("x2, risk .01",1.,2.,.01),("x2, risk .05",1.,2.,.05),("x1.25, risk .20, slope 2",2.,1.25,.2)):
    for n in(1000,4000,16000):
        out=[]
        for _ in range(400):
            V=rng.normal(size=n);g=1/(1+np.exp(-sl*V));A=rng.binomial(1,g);Y=rng.binomial(1,q,n).astype(float);gap=od*g/(od*g+1-g)-g;sg=np.sign(od-1)
            qm=LR().fit(np.column_stack([A,V]),Y);Qf=lambda lv:qm.predict_proba(np.column_stack([np.full(n,lv),V]))[:,1]
            v=np.sum((np.where(A==1,gap/g,gap/(1-g))*(Y-q))**2)/n**2
            out.append(np.sqrt(1+sum(group(sg*gap,gl,np.where(A==lv,Y,np.nan),np.where(A==lv,Y-q,0),n,None,Qf(lv)) for lv,gl in((1,g),(0,1-g)))/v))
        print("%-26s n %5d: median %.3f, 95%% point %.3f"%(name,n,*np.quantile(out,[.5,.95])))
