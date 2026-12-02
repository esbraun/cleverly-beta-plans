import numpy as np
from scipy.stats import norm
from oracle import gen, std
import sys
reps=int(sys.argv[1]); n=int(sys.argv[2])
out=[]
for s in range(reps):
    r=np.random.default_rng(1900+s)
    X,A,mu,v,cl=gen(n,False,r); d=A+0.5; ratio=np.exp(0.5*(A-mu)-0.125)
    sd=A.std(); As=(A-A.mean())/sd; ds=(d-A.mean())/sd
    Ws=np.tanh(np.column_stack([std(X[:,j]) for j in range(5)]))
    H=lambda x: np.column_stack([np.ones_like(x),np.tanh(x),np.tanh(x)**2,Ws,np.tanh(x)[:,None]*Ws])
    phi=ratio[:,None]*H(As)-H(ds)
    out.append(np.abs(phi.mean(0)/(phi.std(0,ddof=1)/np.sqrt(n))).max())
print("bounded n",n,"family",np.mean(np.array(out)>norm.ppf(1-0.025/13)))
