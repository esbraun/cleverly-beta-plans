"""Directed search: treat all against treat all but S; S holds 2 or 3 parts with unlike, never equal, treatment chances. reach.draw's rule, known mechanism."""
import sys,numpy as np,pandas as pd
from multiprocessing import get_context
from reach import draw
def f(s):
    rng=np.random.default_rng([91,s]);n=int(rng.choice([3000,6000,20000]));g0=0;G=rng.uniform(.04,.6,3)*1.;m=10**rng.uniform(.1,2.2,3) # expected treated rows
    if True: G=np.full(3,rng.choice([.1,.2,.3,.5]))
    w=m/G/n;w[2]*=rng.random()<.5
    if w.sum()>.3 or G.max()>.95: return None
    t=lambda:rng.choice([.01,.02,.03,.05,.08,.15,.3,.5,.8,.9,.95,.98]);q=[(.2,.2)]
    for j in range(3):
        a=t();q.append((a,a if rng.random()<.6 else t()))
    g0=G[0];W=np.r_[1-w.sum(),w];g=np.r_[g0,G];D=draw(n,W,g,q,np.ones(4),np.array([1,0,0,0.]),4000,s,False)
    return None if len(D)<2000 else dict(s=s,n=n,added=1-D.added.mean(),none=1-D.none.mean(),mover=1-D.mover.mean(),len=D.len.mean(),r=D.r.median(),w=np.round(W,4).tolist(),g=np.round(g,3).tolist(),q=q,ET=np.round(W*n*g,1).tolist())
if __name__=="__main__":
    with get_context("spawn").Pool(4) as P:D=pd.DataFrame([x for x in P.map(f,range(int(sys.argv[1]),int(sys.argv[2])),chunksize=16) if x])
    print(len(D),[(c,int((D[c]<.93).sum()),int((D[c]<.92).sum()),round(D[c].min(),3)) for c in("mover","none","added")]);pd.set_option("display.width",300,"display.max_colwidth",120);print(D.sort_values("added").head(25).to_string())
