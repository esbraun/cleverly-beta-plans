"""Directed search on sides of 1.5 to 12 expected rows, with reach.py's rule: treat all against treat all but S."""
import numpy as np
from multiprocessing import get_context
from reach import draw
def f(a):
    n,m1,g,q1,q0=a;w=m1/(n*g)
    if w>.4 or n*w*(1-g)<.5: return None
    D=draw(n,np.array([(1-w)/3,w,(1-w)/3,(1-w)/3]),np.full(4,g),[(.2,.2),(q0,q1),(.2,.2),(.2,.2)],np.ones(4),np.array([1,0,1,1.]),20000,int(n+1000*m1+100*g*7+q1*991+q0*13))
    return None if len(D)<10000 else (1-D.added.mean(),*a,1-D.none.mean(),1-D.mover.mean())
if __name__=="__main__":
    J=[(n,m,g,a,b) for n in(1000,6000) for m in(1.5,3,5,8,12) for g in(.05,.3,.5) for a in(.03,.1,.2,.35,.5,.7,.9) for b in(.05,.2,.5,.8)]
    with get_context("spawn").Pool(4) as P:R=sorted(x for x in P.map(f,J,chunksize=8) if x)
    print(len(R),"laws; under .93:",sum(x[0]<.93 for x in R),"| nothing added:",sum(x[6]<.93 for x in R),"MOVER:",sum(x[7]<.93 for x in R))
    for x in R[:5]:print("cov %.3f | n %d, expected treated in S %.1f, g %.2f, risks %.2f %.2f | nothing added %.3f MOVER %.3f"%x)
