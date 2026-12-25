"""Nearly coincident design rows: the check, and the solver, over the row distance."""
from common import *
from cleverly.fluctuation._score import finite_root, separated_rows, certified_root
for gap in (1,1e-3,1e-5,3e-6,1e-6,1e-7,1e-8,1e-10):
    X=np.repeat([[1,1.],[1,1+gap]],50,axis=0)
    out=[]
    for y in (np.repeat([0.,1.],50),np.repeat([1.,0.],50)):
        out+= [certified_root(X,y,np.ones(100),np.full(100,.5)),finite_root(X,y,np.ones(100),np.full(100,.5)),int(separated_rows(X,y,np.ones(100)).sum())]
    print("gap %.0e"%gap,"certified, finite, rows:",out)
rng=np.random.default_rng(3)
bad=0
for i in range(300):   # overlapping, near-collinear: must report a root
    n=60; v=rng.normal(size=n); X=np.column_stack([np.ones(n),1+10.**-rng.integers(4,11)*v]); y=rng.binomial(1,ex(.5*v)).astype(float)
    sep = (v[y==1].min()>v[y==0].max()) or (v[y==1].max()<v[y==0].min())
    bad+= finite_root(X,y,np.ones(n),np.full(n,.5)) == sep
print("overlapping near-collinear designs misread:",bad,"of 300")
