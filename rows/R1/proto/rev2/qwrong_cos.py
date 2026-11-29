# Law NA, cell D-Qwrong, with the rev-2 default learner: tensor cosine sieve J(n) = max(4, floor(n^(1/5))),
# scalar penalty l(n) c1 Phi^-1(1-0.1/2p)/sqrt(n) with c1 = 1/2 (scalarpen.py), one training fold of
# 0.9 n rows: bias term in SD units and in raw units, and the treated-arm relative error.
import numpy as np
from scipy.optimize import minimize
exec(open('scalarpen.py').read().split("for n in (1000,4000):")[0])
Q=lambda A: ex(lq(A)); Q1,Q0=Q(1),Q(0); ate=np.sum(pw*(Q1-Q0))
V=np.sum(pw*((Q1-Q0-ate)**2+Q1*(1-Q1)/g1+Q0*(1-Q0)/(1-g1)))
X=lambda A: np.column_stack([np.ones_like(W1),np.full_like(W1,A),W1,W2,W3])
def nll(beta):
    s=0
    for A,pa in ((1,g1),(0,1-g1)):
        p=ex(X(A)@beta);y=Q(A); s-=np.sum(pw*pa*(y*np.log(p)+(1-y)*np.log(1-p)))
    return s
beta=minimize(nll,np.zeros(5),method='BFGS').x; Qb={1:ex(X(1)@beta),0:ex(X(0)@beta)}
for n in (1000,2000,4000):
    out=[];err=[]; m=int(0.9*n); J=max(4,int(m**0.2))
    for r in range(10):
        W=np.column_stack([rng.uniform(-1,1,m),rng.uniform(-1,1,m),rng.binomial(1,.5,m)])
        g=ex(0.2+0.5*W[:,0]-0.4*W[:,1]+1.6*W[:,0]*W[:,1]*(2*W[:,2]-1)); A=rng.binomial(1,g)
        Bs=cos_dense(W,W,J); Bq=cos_dense(Wq,W,J); b=0
        for arm,pa in ((1,g1),(0,1-g1)):
            ah=Bq@fit_scalar(Bs*(A==arm)[:,None],Bs,0.5,ell(m))
            t=np.sum(pw*pa*(ah-1/pa)*(Q(arm)-Qb[arm])); b+= t if arm==1 else -t
            if arm==1: err.append(np.sqrt(np.sum(pw*pa*(ah-1/pa)**2)/np.sum(pw/pa)))
        out.append(b)
    print(f"n={n} J={J}: bias/SD={np.mean(out)/np.sqrt(V/n):+.3f} raw={np.mean(out):.5f} rel err alpha1={np.mean(err):.3f}")
