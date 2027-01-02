"""Unregistered arithmetic fixtures for the scalar and array implementations."""
import sys
import numpy as np
from dataclasses import replace
from cleverly.inference import _hidden as h
from tests.unit.test_correlated_contrast_interval import _record
tag=sys.argv[1]
values=[]
def add(*x):
    for a in x:
        values.extend(np.ravel(a))
# Both pole guards, including exact ties at the eighth ulp.
for kind in ("rr","or","complement"):
    for u in (0,1,4,7,8,9,16,32):
        x=np.full(3,.25)
        a=np.array([.1,u*np.spacing(.25),.2])
        new,other,valid=h._moved_means(x,x,x,x,a,a)
        add(new,other,valid,h._mar_guard(x,x,a,new,kind),
            h._mar_guard(x,x,a,1-np.array([.1,u*np.spacing(1.),.2]),kind))
for m in (1,3,7):
    # Ordered empty groups followed by endpoints, near ties and one mixed tie.
    n=120
    left,right=[],[]
    for f in range(m):
        ids=np.arange(n)+f*n
        unit=ids//3
        a=(ids%2).astype(int)
        y=np.where((ids%n)<45,np.nan,np.where((ids%n)<105,0.,ids%2))
        p=np.repeat(np.linspace(.01,.95,n//2),2)
        p[1::2]*=1+1e-10
        raw=np.column_stack((1-p,p))
        raw[:3,1]=0
        for arm,side in ((1,left),(0,right)):
            pred=(.05+.75*p) if arm else (.7-.3*p)
            rec=_record(a,y,float(arm),q=pred,raw=raw,rows=ids,residual=np.nan_to_num(y-pred))
            surface=h._Surface(np.column_stack((pred,pred)),np.sin(ids)*.2,unit,(n,),(pred.mean(),))
            side.append(replace(rec,surface=surface,orders=((raw,raw,False),)))
    x,z=h.fold_record(left),h.fold_record(right)
    for pooled in (True,False):
        for kind in ("level","difference","rr","or","complement"):
            add(h._mar_bound(x,z if kind!="level" else x,kind,.05,pooled,True))
# Exercise long runs of empty and one-sided prefixes for every operand.
n=18001
g=np.arange(n)%5
u=1/np.bincount(g)[g]
a=np.linspace(.1,.9,n)
y=np.where(np.arange(n)<4321,np.nan,0.)
cuts=h._qualifying_cuts(-a,y,.05,None)
for tilt in (0.,-1.,1.):
    raw=h._risk_moves(cuts,g,u,a,1-a,a,1-a,1-a,a,tilt)
    rows=raw if isinstance(raw,tuple) else tuple(np.asarray(x) for x in zip(*raw))
    add(*rows)
print("scalars",len(values),"finite",np.isfinite(values).all())
np.save(tag+"-edges.npy",np.asarray(values,dtype=float))
