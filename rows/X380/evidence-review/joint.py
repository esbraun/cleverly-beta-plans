"""Joint Wald test of all coefficients at the truth, main against guard, at the library's own reference law."""
import sys,warnings,pickle,numpy as np
import guard as G,oracle as O,hard
from guard import L
from cleverly.inference._joint_reference import joint_p_value
from cleverly.exceptions import CleverlyError
warnings.simplefilter("ignore"); i,lo,hi=map(int,sys.argv[1:]); t=hard.CASES[i]; tr=O.truth(t); out=[]
for x in range(lo,hi):
    _,fit,names=O.prepare(t,x); c=[]
    def w(p,j,n,**k):
        a=G.REAL(p,j,n,**k); raw=L.first_order_curve(p,j,n,k.get("fixed")); b,f,T,al=G.stats(a,raw,k); c.append((a.design,b,G.cov(G.apply(a,raw,k,al).curve,k),al)); return a
    G.install(w)
    try: r=fit()
    except (CleverlyError,ValueError,RuntimeError,np.linalg.LinAlgError): continue
    if len(c)!=1: continue
    d,b,g,al=c[0]; e=np.array([r.estimates[q].psi for q in names])-tr; I=np.eye(len(e))
    # the slopes, without the intercept
    C=I[1:]
    def p(S,M):
        try: return joint_p_value(float((M@e)@np.linalg.solve(M@S@M.T,M@e)),d,M).value
        except Exception as z: return repr(z)[:60]
    out.append((al,*[p(S,M) for M in (I[1:3],C) for S in ((b,g) if al<1 else (b,b))]))
pickle.dump(out,open(f"/tmp/r/out/j{i}-{lo}.pkl","wb"))
a=[o for o in out if all(isinstance(v,float) for v in o)]; print(i,lo,"fits",len(out),"read",len(a),"active",sum(o[0]<1 for o in a),"rejections main/guard 2 slopes",sum(o[1]<.05 for o in a),sum(o[2]<.05 for o in a),"all slopes",sum(o[3]<.05 for o in a),sum(o[4]<.05 for o in a), next((o for o in out if any(isinstance(v,str) for v in o)),""))
