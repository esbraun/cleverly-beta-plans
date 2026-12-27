from common import *
import os,time
from a import rule
from cleverly.longitudinal import *
from sklearn.linear_model import LogisticRegression, LinearRegression
LR=lambda:LogisticRegression(C=1e3)
def mk(regs,ref,hz,hazard=True,**k):
    kw=dict(survival_model="hazard") if hazard else dict(pseudo_learner=LinearRegression())
    kw.update(k)
    return LTMLE(regs,reference=ref,horizons=list(hz),simultaneous=False,random_state=0,n_folds=2,outcome_learner=LR(),treatment_learner=LR(),**kw)
def go(tag,d,regs,ref,hz,outcome,modes=("off","drop","iter"),fx={},**kw):
    out={}
    for m in modes:
        os.environ["X347"]="off" if m=="iter" else m
        try: r=mk(regs,ref,hz,m!="iter",**{k:v for k,v in kw.items() if m!="iter" or k not in("targeting","node_bounds","step_bound","iterate")}).fit(d,outcome=outcome,treatment=fx.get("treatment","A"),baseline=["W"],**{k:v for k,v in fx.items() if k!="treatment"})
        except Exception as e: print("==",tag,m,"RAISED",type(e).__name__,str(e)[:350]); continue
        print("==",tag,m,"conv",sorted({f.hazard.converged for f in r.fits.values() if f.hazard}))
        for k,e in r.estimates.items():
            try: ci="CI(%.4g,%.4g)"%tuple(e.ci)
            except Exception: ci="none"
            print(f"  {k:44s} {e.psi!r:24} plug={e.plugin_std_error:.5g} {ci} {e.inference}")
        out[m]=r
    return out
def panel(g,n,haz):  # haz list of (n,) or (n,J)
    alive=np.ones(n,bool); c=np.zeros((n,len(haz)),int)
    for k,h in enumerate(haz):
        h=np.asarray(h,float); h=h[:,None] if h.ndim==1 else h
        u=g.random(n); cum=np.cumsum(h,1)
        for j in range(h.shape[1]):
            hit=alive&(u<cum[:,j])&(u>=(cum[:,j-1] if j else 0)); c[hit,k:]=j+1
        alive=c[:,k]==0
    return c
