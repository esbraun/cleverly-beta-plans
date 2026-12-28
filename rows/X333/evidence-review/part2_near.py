"""How close plausible modifier codings come to the three cuts: designs only, five folds."""
import numpy as np, sys
from cleverly.estimators._projection_rank import unidentified_terms, dependent_columns
rng=np.random.default_rng(20261228); R=400
def unit_min(g):
    s=np.sqrt(np.diag(g)); v=np.linalg.eigvalsh(g/np.outer(s,s)); return v[0]/v[-1]
laws={
 "age 18-90 + age^2":lambda n:(rng.uniform(18,90,n),2),
 "year 2015-2024":lambda n:(rng.integers(2015,2025,n).astype(float),1),
 "year + year^2, 2015-2024":lambda n:(rng.integers(2015,2025,n).astype(float),2),
 "year + year^2, 1960-2024":lambda n:(rng.integers(1960,2025,n).astype(float),2),
 "year + year^2, 1900-2024":lambda n:(rng.integers(1900,2025,n).astype(float),2),
 "body temp K + square":lambda n:(rng.normal(310,.7,n),2),
 "temp C 37 +- 0.7, cubic":lambda n:(rng.normal(37,.7,n),3),
 "day serial 45000 +- 1y":lambda n:(45000+rng.integers(0,365,n).astype(float),1),
 "unix seconds, 5 years":lambda n:(1.7e9+rng.uniform(0,1.6e8,n),1),
 "unix seconds, 1 week":lambda n:(1.7e9+rng.uniform(0,6e5,n),1),
 "unix seconds, 1 day":lambda n:(1.7e9+rng.uniform(0,86400,n),1),
 "YYYYMMDD in one year":lambda n:(20260000.+100*rng.integers(1,13,n)+rng.integers(1,29,n),1),
 "lognormal sd 2":lambda n:(np.exp(rng.normal(0,2,n)),1),
 "lognormal sd 2 + square":lambda n:(np.exp(rng.normal(0,2,n)),2),
 "lognormal sd 3 + square":lambda n:(np.exp(rng.normal(0,3,n)),2),
}
print(f"{'law':30s} n | whole min-eig median | whole refused | any fold below 1e-10 while whole ok | any fold's logistic-Hessian ratio below 1e-12 while whole ok")
for name,law in laws.items():
    for n in (300,2000):
        me=[];ref=a=b=0
        for _ in range(R):
            u,deg=law(n); x=np.column_stack([u**k for k in range(deg+1)])
            g=x.T@x; me.append(unit_min(g))
            if unidentified_terms(g): ref+=1; continue
            p=1/(1+np.exp(-(.8*rng.normal(size=n)))) ; h=4*p*(1-p)
            fo=np.array_split(rng.permutation(n),5)
            a+=any(unidentified_terms(x[f].T@x[f]) for f in fo)
            b+=any(unit_min((x[f]*h[f,None]).T@x[f])<1e-12 for f in fo)
        print(f"{name:30s} {n} | {np.median(me):.1e} | {ref/R:.2f} | {a/R:.3f} | {b/R:.3f}")
