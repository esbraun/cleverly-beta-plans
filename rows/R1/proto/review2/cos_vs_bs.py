# Like-for-like: default scalar tuning (c1 = 1/2, l(n)) on law NA treated arm, cosine tensor J=4/5
# against the B-spline tensor with 0/1 interior knots (same column counts), 10 draws per n.
import os, numpy as np
os.chdir('/home/user/cleverly-beta-plans/rows/R1/proto/rev2')
exec(open('scalarpen.py').read().split("for n in (1000,4000):")[0])
rng=np.random.default_rng(3)
for n in (1000,4000):
    m=int(0.9*n); res={}
    for rep in range(10):
        W=np.column_stack([rng.uniform(-1,1,m),rng.uniform(-1,1,m),rng.binomial(1,.5,m)])
        g=ex(0.2+0.5*W[:,0]-0.4*W[:,1]+1.6*W[:,0]*W[:,1]*(2*W[:,2]-1)); A=rng.binomial(1,g)
        for name,mk in (("cos J=4",lambda X: cos_dense(X,W,4)),("cos J=5",lambda X: cos_dense(X,W,5)),("bspl k=0",lambda X: dense(X,W,0)),("bspl k=1",lambda X: dense(X,W,1))):
            Bs=mk(W); Bq=mk(Wq); ah=Bq@fit_scalar(Bs*(A==1)[:,None],Bs,0.5,ell(m))
            res.setdefault(name,[]).append(np.sqrt(np.sum(pw*g1*(ah-1/g1)**2)/np.sum(pw/g1)))
    print(n,"; ".join(f"{k}: {np.mean(v):.3f}" for k,v in res.items()))
