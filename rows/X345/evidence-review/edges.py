import numpy as np
from types import SimpleNamespace
from cleverly.estimators.tmle import _coefficients_on_constant_cells as codes
from cleverly.inference._projection_leverage import distinct_rows
from cleverly.inference.influence import constant_outcome_cells
a=np.tile([0,0,1,1],3)
x=np.repeat(np.arange(3),4)
D=np.stack([np.ones_like(x),x],axis=1)
d=np.stack([D,D],axis=1)
w=np.stack([x<2,x<0],axis=1).astype(float)
y=np.array([.3,.3,1,0,1,0,1,0,0,1,0,1])
def read():
 return sorted(codes(y,a,x>=0,x>=0,msm=SimpleNamespace(design=d,weights=w,arms=(0,1)),contrast=None))
print(read(),distinct_rows(d,w,np.arange(len(x)),limit=2))
y[1]=.1+.2
print(read(),np.ptp(y[:2]),8*np.finfo(float).eps)
z=np.array([5.,5.,7.,np.nan,0.,1.])
wt=np.array([1.,1.,0.,1.,1.,1.])
print(sorted(constant_outcome_cells(z,[0,0,0,0,1,1],np.arange(6),weights=wt,observed=np.isfinite(z))))
for M in [1.,1e6,1e15]:
 print(M,8*np.finfo(float).eps*M,1<=8*np.finfo(float).eps*M)
