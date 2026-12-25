"""Hazard targeting with a logistic hazard: convergence, estimate, time. Loss limit against the base."""
from common import *
import time
from sklearn.linear_model import LogisticRegression
from cleverly.longitudinal import LTMLE
D,n,rate,T,algo,strength=int(sys.argv[1]),int(sys.argv[2]),float(sys.argv[3]),int(sys.argv[4]),sys.argv[5],float(sys.argv[6])
t0=time.time()
for s in range(D):
    r=np.random.default_rng(s); W=r.normal(size=(n,2)); a=r.binomial(1,ex(strength*W[:,0]+.5*W[:,1]))
    y=np.zeros(n,bool); d=dict(W1=W[:,0],W2=W[:,1],A=a)
    for t in range(1,T+1):
        h=np.minimum(rate*np.exp(.7*W[:,0]+.4*W[:,1]+.3*a),.9); y=y|(r.random(n)<h); d[f"Y{t}"]=y.astype(int)
    d=pd.DataFrame(d)
    try: f=LTMLE({"a1":1,"a0":0},reference="a0",outcome_learner=LogisticRegression(),treatment_learner=LogisticRegression(),horizons=[T],random_state=0,simultaneous=False,survival_model="hazard",targeting=algo,n_folds=int(sys.argv[7]) if len(sys.argv)>7 else 2,**({"step_size":.01} if algo=="one_step" else {})).fit(d,outcome=[f"Y{t}" for t in range(1,T+1)],treatment="A",baseline=["W1","W2"])
    except Exception as e: print(s,type(e).__name__,str(e)[:120]); continue
    e=f[f"ate_regimen[a1 vs a0 @ t={T}]"]; h=next(iter(f.fits.values())).hazard
    print(s,"psi %.8f se %.8f conv %s it %d %s"%(e.psi,e.plugin_std_error,h.converged,h.n_iter,h.failure))
print("time %.1f"%(time.time()-t0))
