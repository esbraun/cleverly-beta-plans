"""Survival C-TMLE per draw: estimate, convergence, warnings, time."""
from common import *
import time
from sklearn.linear_model import LogisticRegression
from cleverly.longitudinal import SurvivalCTMLE
a0,D,n,rate=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),float(sys.argv[4])
T0=time.time()
for s in range(a0,D):
    r=np.random.default_rng(s); W=r.normal(size=(n,3)); a=r.binomial(1,ex(1.0*W[:,0]+.6*W[:,1]))
    h=np.minimum(rate*np.exp(.8*W[:,1]+.5*W[:,2]+.3*a),.9); y1=r.random(n)<h; y2=y1|(r.random(n)<h)
    d=pd.DataFrame(dict(W1=W[:,0],W2=W[:,1],W3=W[:,2],A=a,Y1=y1.astype(int),Y2=y2.astype(int)))
    t=time.time()
    try: f=SurvivalCTMLE({"a1":1,"a0":0},reference="a0",outcome_learner=LogisticRegression(),horizons=[2],random_state=0,simultaneous=False).fit(d,outcome=["Y1","Y2"],treatment="A",baseline=["W1","W2","W3"])
    except Exception as e: print(s,type(e).__name__,str(e)[:150]); continue
    e=f["ate_regimen[a1 vs a0 @ t=2]"]; hz=[x.hazard for x in f.fits.values()]
    print(s,"psi %.8f se %.8f conv %s it %d %s t %.1f"%(e.psi,e.plugin_std_error,all(h.converged for h in hz),sum(h.n_iter for h in hz),[h.failure for h in hz if h.failure][:1] or None,time.time()-t))
    if s==a0 and len(sys.argv)>5: print([x for x in dir(f) if not x.startswith("_")]); print(f.selection)
print("time %.1f"%(time.time()-T0))
