from common import *
import os,time
from a import rule
from cleverly.longitudinal import LTMLE, DynamicRegimen
from sklearn.linear_model import LogisticRegression, LinearRegression
which=sys.argv[1]
def go(tag,d,regs,ref,hz=(1,2),modes=("off","drop"),outcome=("Y1","Y2"),names=None,both=True,extra={},**kw):
    for m in modes:
        for hazard in ((True,False) if both and m=="off" else (True,)):
            os.environ["X347"]=m
            k=dict(kw)
            k.update(dict(survival_model="hazard") if hazard else dict(pseudo_learner=LinearRegression()))
            t=time.time()
            try:
                r=LTMLE(regs,reference=ref,horizons=list(hz),simultaneous=False,random_state=0,n_folds=2,outcome_learner=LogisticRegression(C=1e3),treatment_learner=LogisticRegression(C=1e3),**k).fit(d,outcome=list(outcome),treatment="A",baseline=["W"],**extra)
            except Exception as e:
                print(tag,m,hazard,"RAISED",type(e).__name__,str(e)[:300]); continue
            print("==",tag,m,"hazard" if hazard else "iterated","conv",[(k,f.hazard.converged) if f.hazard else None for k,f in r.fits.items()][:6],round(time.time()-t,1))
            show("",r,names)
            if which=="rmst":
                try: print(r.rmst().to_string() if hasattr(r.rmst(),"to_string") else r.rmst())
                except Exception as e: print("rmst",type(e).__name__,str(e)[:300])
    return
g=np.random.default_rng(1); n=1000
w=g.integers(0,2,n); a=g.integers(0,2,n)
def surv(h1,h2):
    e1=g.random(n)<h1; e2=~e1&(g.random(n)<h2); return e1.astype(int),(e1|e2).astype(int)
f=a==w
R={"rule":rule,"ctl":0}
if which=="empty": 
    y1,y2=surv(np.where(f,0,.2),np.where(f,0,.2)); go("empty",pd.DataFrame(dict(W=w,A=a,Y1=y1,Y2=y2)),R,"ctl")
if which in("late","rmst"):
    y1,y2=surv(np.where(f,0,.2),np.where(f,.1,.2)); go("late",pd.DataFrame(dict(W=w,A=a,Y1=y1,Y2=y2)),R,"ctl"); 
    os.environ["X347"]="drop"
if which=="late1":
    y1,y2=surv(np.where(f,0,.2),np.where(f,.1,.2)); go("late1",pd.DataFrame(dict(W=w,A=a,Y1=y1,Y2=y2)),R,"ctl",targeting="one_step",both=False)
if which=="full":
    y1,y2=surv(np.where(f,.3,.2),np.where(f,1,.2)); go("full",pd.DataFrame(dict(W=w,A=a,Y1=y1,Y2=y2)),R,"ctl")
if which=="weights":
    y1,y2=surv(np.where(f,0,.2),np.where(f,0,.2)); wt=np.ones(n); i=np.flatnonzero(f)[:5]; y1[i]=1;y2[i]=1; wt[i]=0
    go("weights",pd.DataFrame(dict(W=w,A=a,Y1=y1,Y2=y2,wt=wt)),R,"ctl",extra=dict(weights="wt"))
if which=="cluster":
    y1,y2=surv(np.where(f,0,.2),np.where(f,0,.2)); go("cluster",pd.DataFrame(dict(W=w,A=a,Y1=y1,Y2=y2,id=np.arange(n)//10)),R,"ctl",extra=dict(id="id"))
if which=="repeats":
    y1,y2=surv(np.where(f,0,.2),np.where(f,0,.2)); go("repeats",pd.DataFrame(dict(W=w,A=a,Y1=y1,Y2=y2)),R,"ctl",n_repeats=2,cross_fit=True)
if which=="bootstrap":
    y1,y2=surv(np.where(f,0,.2),np.where(f,.05,.2)); go("boot",pd.DataFrame(dict(W=w,A=a,Y1=y1,Y2=y2)),R,"ctl",n_bootstrap=20,both=False)
if which=="bounds":
    y1,y2=surv(np.where(f,0,.2),np.where(f,0,.2)); d=pd.DataFrame(dict(W=w,A=a,Y1=y1,Y2=y2))
    import inspect; print([p for p in inspect.signature(LTMLE).parameters])
