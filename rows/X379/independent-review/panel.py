"""argv[1]: src root. Dump fit results on a seeded panel; compare afterwards."""
import sys; sys.path.insert(0,sys.argv[1])
import numpy as np, pickle
from scipy.special import expit
import cleverly; assert sys.argv[1] in cleverly.__file__
from cleverly.learners.parametric import ParametricMechanism as M
g=np.random.default_rng(99); out=[]
def ref(q,y,w,d):
    from scipy.special import logit
    v=logit(np.clip(q,1e-6,1-1e-6)); k=w>0; L=np.longdouble
    Q,R=np.linalg.qr(np.vander((v[k]-np.median(v[k]))/np.ptp(v[k]),d+1,increasing=True)); b=np.zeros(d+1)
    for _ in range(200):
        p=expit(Q@b); s=Q.T@(w[k]*(y[k]-p)); H=Q.T@((w[k]*p*(1-p))[:,None]*Q); st=np.linalg.solve(H,s)
        m=max(1,abs(st).max()/20); b=b+st/m
    r=np.full(len(q),np.nan); r[k]=expit(Q@b); return r
for t in range(1500):
    n=int(g.choice([60,400])); d=int(g.integers(1,5)); c=g.choice([0,-4,4,-7,8,-9]); s=10**g.uniform(-4,.3); x=g.normal(size=n) if t%3 else g.standard_t(3,n)
    q=expit(c+s*x); a=g.binomial(1,expit(g.normal()+g.choice([.5,1,3])*x))*1.
    if t%5==0: a=expit(.5*x)
    w=np.ones(n) if t%2 else g.exponential(size=n)*(g.random(n)>.2)
    try: m=M(degree=d).fit(q,a,w); r=('ok',m.coef_.tobytes(),m.predict(q),getattr(m.diagnostics_,'retry',None)is not None, ref(q,a,w,d) if getattr(m.diagnostics_,'retry',None) else None, w)
    except Exception as e: r=(type(e).__name__,str(e)[:90])
    out.append(r)
pickle.dump(out,open(sys.argv[2],'wb'))
