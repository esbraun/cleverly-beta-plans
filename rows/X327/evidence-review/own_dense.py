"""A dense fit at both commits, with the time of the fit."""
import time, sys
from common import *
for n,ids,wt in ((3000,0,0),(3000,1,0),(3000,0,1),(100000,0,0)):
    r=np.random.default_rng(1); w=r.normal(size=n); a1=r.integers(0,2,n); l2=w+a1+r.normal(size=n); a2=(r.random(n)<1/(1+np.exp(-.4*l2))).astype(int)
    d=pd.DataFrame(dict(W=w,A1=a1,L2=l2,A2=a2,Y=w+l2+a1+.5*a2+r.normal(size=n),id=np.arange(n)//5,wt=r.lognormal(0,.5,n)))
    k=dict(id="id") if ids else {}
    if wt: k["weights"]="wt"
    t=time.time(); res=fit(d,**k); t=time.time()-t
    print(n,"ids" if ids else "", "weights" if wt else "", f"{t:.2f}s"); 
    for x in (FIRST,SECOND,MODIFIER,CONTRAST): e=res[x]; print("  ",x, repr(float(e.psi)), repr(float(e.std_error)), [round(float(c),9) for c in e.ci], e.reference_df)
