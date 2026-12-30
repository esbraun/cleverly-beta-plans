"""The law of the second round's section 2 in package fits: 300 rows, half in a shared stratum where about 3 people follow the common level at node 2.
Rows, chances and risks as in nodes.py, kind "empty". Arguments: fits."""
import sys;sys.path.insert(0,__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)),"../../evidence"))
import nodes,numpy as np
from multiprocessing import get_context
V={k:("empty",n,(.5,.5),(.5,g,.5),None,None,((.5,.5),(.5,x),(w,y))) for k,(n,g,x,y,w) in {"3 followers, risks .5, .1, .8":(300,.04,.5,.1,.8),"3 followers, risks .5, .4, .6":(300,.04,.5,.4,.6),"8 followers, risks .5, .1, .8":(800,.04,.5,.1,.8),"8 followers, risks .5, .4, .6":(800,.04,.5,.4,.6)}.items()}
nodes.LAWS.update(V)
def one(a): return nodes.one(a)
if __name__=="__main__":
    N=int(sys.argv[1])
    with get_context("spawn").Pool(4) as P:R=P.map(one,[(c,i) for c in V for i in range(N)],chunksize=5)
    for c in V:
        f=[r for r in R if r[0]==c];A=np.array([r[2:] for r in f],float);use=~np.isnan(A[:,0]);sh=use&np.array(["withheld" not in r[1] for r in f])
        for nm,u in(("all",use),("interval shown",sh)):
            B=A[u];print(c,"|",nm,len(B),"of",N," | ".join("%s %.3f (%.3f, %.3f)"%(k,1-B[:,2*j].mean()-B[:,2*j+1].mean(),B[:,2*j].mean(),B[:,2*j+1].mean()) for j,k in enumerate(["today"]+nodes.RULES[:3])),"| flagged %.2f"%B[:,-2].mean())
