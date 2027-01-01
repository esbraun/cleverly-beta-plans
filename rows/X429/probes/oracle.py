from types import SimpleNamespace
from scipy.optimize import brentq
from scipy.special import logit,expit
from norm import ip,norm,np,raw
from check import run

def root(a,g,h,w,*,bounds):
    x=h[:,0]
    def at(e): return np.clip(expit(logit(g)+e*x),*bounds)
    def score(e): return w@((a-at(e))*x)
    t=1/max(abs(x))
    while score(-t)*score(t)>0: t*=2
    e=brentq(score,-t,t,xtol=t*1e-15,maxiter=200)
    return SimpleNamespace(propensity=at(e),epsilon=np.array([e]),failure=None)

for c in (1e-4,1,1e6):
    for method in (raw,norm):
        out=[]
        for i in range(20):
            def get(m):
                ip.solve_bounded_mechanism=m
                f,e,w=run(i,c)
                return np.array([e.psi,e.std_error,*e.ci]),bool(w)
            a,u=get(method)
            b,v=get(root)
            out.append([u,v,abs(a[0]-b[0])/b[1],max(abs(a-b))/b[1]])
        print(c,method.__name__,np.sum(out,0)[:2],np.max(out,0)[2:])
