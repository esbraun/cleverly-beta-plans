"""Does the second partition withhold more than today's on ordinary double-precision designs? Same level check, no fit."""
import numpy as np, os, importlib.util
from collections import Counter
from cleverly._model_scope import _row_support
spec=importlib.util.spec_from_file_location("base",os.environ["BASE_SCOPE"]); base=importlib.util.module_from_spec(spec); spec.loader.exec_module(base)
rng=np.random.default_rng(41799); C=Counter()
def held(Y,A,rows):
    return any(rows[A==l].any() and np.ptp(Y[(A==l)&rows])==0 for l in(0,1))
for i in range(400):
    n=int(rng.choice([120,300,1000])); q=rng.choice([.03,.1,.3]); g=(rng.random(n)<q).astype(float); v=rng.normal(size=n); one=np.ones(n)
    a=rng.integers(2,size=n); y=(rng.random(n)<rng.choice([.02,.1,.3])).astype(float)
    D={"dummies":np.c_[one,g],"group lines":np.c_[one,g,v,g*v],"standardized lines":np.c_[one,(g-g.mean())/(g.std()+1e-9),v,(g-g.mean())*v],
     "shared slope":np.c_[one,g,v],"shared lognormal 2":np.c_[one,g,np.exp(2*v)],"shared lognormal 4":np.c_[one,g,np.exp(4*v)],
     "near copy":np.c_[one,g,v,v+1e-4*rng.normal(size=n)],"offset copy 1e-4":np.c_[one,v,v+1e-4*g],"year":np.c_[one,g,2000.+rng.integers(0,25,n)],
     "spline":np.c_[one,g,v,v*v,v**3,np.maximum(v,0)**3],"kernel":np.exp(-.5*((v[:,None]-np.arange(-2,3))/.5)**2),"kernel narrow":np.exp(-.5*((v[:,None]-np.arange(-2,3))/.2)**2)}
    for k,x in D.items():
        if not g.any() or np.linalg.matrix_rank(x/abs(x).max(0))<x.shape[1]: continue
        X=x[:,None]; o=np.ones((n,1)); W,L,U=_row_support(X,o[:,0],o,o); G,L0,U0=base._row_support(X,o[:,0],o,o); assert np.array_equal(L,L0) and np.array_equal(U,U0)
        C[k,"fits"]+=1
        for j in range(x.shape[1]):
            r=L[:,0,j]
            today=U[j] or held(y,a,r) or any(held(y,a,r&(G[:,0]==b)) for b in np.unique(G[r]))
            new=U[j] or held(y,a,r) or any(held(y,a,r&(W[:,0]==b)) for b in np.unique(W[r]))
            C[k,"terms"]+=1; C[k,"today"]+=bool(today); C[k,"lost"]+=bool(today and not new); C[k,"added"]+=bool(new and not today)
for k in D: print(k,{t:C[k,t] for t in("fits","terms","today","added","lost")})
