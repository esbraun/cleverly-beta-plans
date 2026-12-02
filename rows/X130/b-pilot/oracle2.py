import numpy as np
from scipy.stats import norm
from oracle import gen, std
import sys
reps=int(sys.argv[1]); n=int(sys.argv[2])
names=["1","A","A2"]+[f"W{j}" for j in range(5)]+[f"AW{j}" for j in range(5)]
Z=[]
for s in range(reps):
    r=np.random.default_rng(900+s)
    X,A,mu,v,cl=gen(n,False,r); d=A+0.5; ratio=np.exp(0.5*(A-mu)-0.125)
    sd=A.std(); As=(A-A.mean())/sd; ds=(d-A.mean())/sd
    Ws=np.column_stack([std(X[:,j]) for j in range(5)])
    H=lambda x: np.column_stack([np.ones_like(x),x,x**2,Ws,x[:,None]*Ws])
    phi=ratio[:,None]*H(As)-H(ds)
    Z.append(phi.mean(0)/(phi.std(0,ddof=1)/np.sqrt(n)))
Z=np.array(Z); c=norm.ppf(1-0.025/13)
print("n",n,"family",np.mean(np.abs(Z).max(1)>c))
for k,nm in enumerate(names): print(nm, "rej", np.mean(np.abs(Z[:,k])>c).round(4), "mean z", Z[:,k].mean().round(3), "sd z", Z[:,k].std().round(3))
