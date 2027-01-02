"""Save old iterator values or compare the new arrays to them for each full prefix."""
from pathlib import Path
import sys
import numpy as np
from cleverly.inference import _hidden as h

def sample(n,folds,shift,empty):
    i=np.arange(n)
    # Unequal weights, zero mass, close and infinite ties, interleaved folds.
    w=(1+i%13).astype(float)
    w[::29]=0
    group=i%folds
    u=w/np.bincount(group,weights=w)[group]
    a=(i%3==0).astype(float)
    F=.1+.05*(i%7)
    D=.9-.02*(i%31)
    PB=.25+.03*(i%19)
    PO=.2+.02*(i%7)
    order=np.arange(n,0,-1,dtype=float)
    order[:3]=np.inf
    order[5]=order[4]*(1-1e-11)
    y=np.full(n,np.nan)
    if not empty:
        y[n//3::7]=1.
        y[-1]=0.
    cuts=h._qualifying_cuts(order,y,.1,None)
    return cuts,group,u,np.ones(n),a,F,D,PB,PO,shift

path=Path(sys.argv[1])
old=sys.argv[2]=="before"
arrays={}
for number,args in enumerate(((31,2,2.,False),(509,7,-1.,True),(1753,5,0.,False),(2031,1,2.,True))):
    result=h._risk_moves(*sample(*args))
    if old:
        result=tuple(map(np.asarray,zip(*result,strict=True)))
    for name,value in zip(("end","target","cb","co","ab","ao"),result,strict=True):
        arrays[f"{number}_{name}"]=value
    print(args,arrays[f"{number}_cb"].shape)
if old:
    np.savez_compressed(path,**arrays)
else:
    maxgap=0.
    with np.load(path) as expected:
        assert set(arrays)==set(expected.files)
        for key,actual in arrays.items():
            reference=expected[key]
            if key.endswith(("end","target")):
                np.testing.assert_array_equal(actual,reference)
            np.testing.assert_allclose(actual,reference,atol=1e-10,rtol=1e-9)
            maxgap=max(maxgap,float(abs(reference-actual).max(initial=0.)))
    print("maximum absolute change",maxgap)
