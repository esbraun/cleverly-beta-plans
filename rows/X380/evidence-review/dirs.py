"""One weight for each generalized direction of (B-KF, T) in place of one weight for all. Critical values held at main's."""
import sys,warnings,pickle,numpy as np
from scipy.linalg import eigh
import guard as G,oracle as O,hard
from guard import L,K
from cleverly.exceptions import CleverlyError
warnings.simplefilter("ignore"); i,lo,hi=map(int,sys.argv[1:]); t=hard.CASES[i]; out=[]; sd=hard.sd
def dirs(y,x,b,f,T):
    s=np.sqrt(np.diag(b+f+T)); e,C=eigh(L._symmetric((b-K*f)/np.outer(s,s)),L._symmetric(T/np.outer(s,s))+1e-12*np.eye(len(s))); d=1/np.maximum(1,e); C=C/s[:,None]
    return ((y@C)*d+np.sqrt(K)*(x@C)*(1-d))@np.linalg.inv(C)
for x in range(lo,hi):
    _,fit,names=O.prepare(t,x); c=[]
    def w(p,j,n,**k):
        a=G.REAL(p,j,n,**k); raw=L.first_order_curve(p,j,n,k.get("fixed")); b,f,T,al=G.stats(a,raw,k); g=G.apply(a,raw,k,al).curve
        z=g if al==1 else dirs(a.curve,raw,b,f,T); c.append((np.array([sd(b),sd(f),sd(G.cov(g,k)),sd(G.cov(z,k)),sd(T)]),al)); return a
    G.install(w)
    try: r=fit()
    except (CleverlyError,ValueError,RuntimeError,np.linalg.LinAlgError): continue
    if not c: continue
    e=[r.estimates[q] for q in names]; out.append((np.array([q.psi for q in e]),np.array([q.supplies_inference for q in e]),np.array([(q.ci[1]-q.ci[0])/2 if q.supplies_inference else np.nan for q in e]),np.concatenate([q[0] for q in c],1),min(q[1] for q in c)))
pickle.dump(out,open(f"/tmp/r/out/d{i}-{lo}.pkl","wb"))
