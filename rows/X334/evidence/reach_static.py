"""The laws of reach.py under .93 beside the static contrast of the rows where the policies differ most (gap over half of the largest)."""
import numpy as np
from multiprocessing import get_context
from reach import law,one
from reach import draw
def f(a):
    seed,s=a;x=law(s,4000,seed);d=one(x)
    if d is None or d["added"]>=.93: return None
    kind,n,w,g,q,p1,p0,R,sd=law(s,40000,seed);gap=np.abs(p1-p0);keep=gap>gap.max()/2;m=int(round(n*w[keep].sum()));ww=np.where(keep,w,0);ww/=ww.sum()
    D=draw(m,ww,g,q,np.ones(4),np.zeros(4),40000,7,False)
    big=draw(n,w,g,q,p1,p0,40000,8,False)
    return f"{seed},{s}",kind,n,1-big.added.mean(),1-big.mover.mean(),m,len(D)/40000,1-D.mover.mean() if len(D) else np.nan,1-D.none.mean() if len(D) else np.nan
if __name__=="__main__":
    import pandas as pd
    J=[(e,int(x)) for e in(1,2) for D in [pd.read_csv(f"/tmp/reach{e}.csv")] for x in D.s[D.added<.93]]
    with get_context("spawn").Pool(4) as P:X=sorted([x for x in P.map(f,J,chunksize=16) if x],key=lambda x:x[3])
    print("seed,law kind n | contrast: new, MOVER | static contrast of the differing rows: rows, share reported, MOVER, skew t")
    for x in X:print("%-7s %-8s %5d | %.3f %.3f | %5d %.2f %.3f %.3f"%x)
