import numpy as np, pandas as pd
from cleverly.datasets import make_longitudinal
def keff(Phi, a):
    out={}
    for l in np.unique(a):
        X=Phi[a==l]; G=X.T@X
        h=np.einsum('ij,jk,ik->i',X,np.linalg.inv(G),X)
        out[int(l)]=(round(1/h.max(),1), len(X))
    return out
for seed in range(5):
    f,_=make_longitudinal(n=300, seed=seed, censoring=False)
    one=np.ones(len(f))
    n1=keff(np.c_[one,f.W1], f.A1.values)
    n2=keff(np.c_[one,f.W1,f.A1], f.A2.values)
    cells={(a1,a2):int(((f.A1==a1)&(f.A2==a2)).sum()) for a1 in (0,1) for a2 in (0,1)}
    print(seed, 'node1', n1, 'node2', n2, 'A1xA2 cells', cells)
