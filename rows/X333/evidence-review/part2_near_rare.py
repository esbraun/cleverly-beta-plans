"""How close plausible modifier codings come to the three cuts: sparse modifiers, designs only, five folds."""
import numpy as np, sys
from cleverly.estimators._projection_rank import unidentified_terms, dependent_columns
rng=np.random.default_rng(20261228); R=400
def unit_min(g):
    s=np.sqrt(np.diag(g)); v=np.linalg.eigvalsh(g/np.outer(s,s)); return v[0]/v[-1]
def um(x):
    x=x[:,np.abs(x).max(0)>0]; return unit_min(x.T@x) if x.shape[1] else 1.
laws={
 "income 3% nonzero + square":lambda n:(np.where(rng.random(n)<.97,0,np.exp(rng.normal(11,1.5,n))),),
 "count 5% nonzero + square":lambda n:(np.where(rng.random(n)<.95,0,rng.poisson(8,n)+1.),),
 "rare 3% x age + rare":None,
}
print("law | n | whole refused | folds exactly dependent (svd<1e-10) | near: gram<1e-10, svd>1e-10 | near for Hessian<1e-12, svd>1e-10  (shares of folds, whole ok)")
for name in laws:
    for n in (300,2000):
        ref=0;c=np.zeros(4)
        for _ in range(4000 if n==300 else 1500):
            if laws[name]: u,=laws[name](n); x=np.column_stack([np.ones(n),u,u*u])
            else: v=(rng.random(n)<.03)*1.; g=rng.uniform(18,90,n); x=np.column_stack([np.ones(n),g,v,v*g])
            if unidentified_terms(x.T@x): ref+=1; continue
            for f in np.array_split(rng.permutation(n),5):
                y=x[f]; dep=dependent_columns(y); c[0]+=1; c[1]+=dep
                c[2]+=(not dep) and bool(unidentified_terms(y.T@y)); c[3]+=(not dep) and um(y)<1e-12
        print(name,n,ref,c[1:]/c[0],"of",int(c[0]))
