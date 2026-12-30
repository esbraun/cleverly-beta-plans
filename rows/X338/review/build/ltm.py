"""library R,H,hold vs my rule() for LTMLE/SDR; saturated hazard coefficients vs the plan contrasts of a plans-only fit"""
import sys; sys.path.insert(0,"/tmp/rv")
from lib import *
g=np.random.default_rng(11); bad=0
def data(n,T=3,ev=False,seed=0):
    g=np.random.default_rng(seed); W=g.normal(size=n); d={"W":W}; al=np.ones(n,bool); lag=0*W; yp=0*W
    for t in range(1,T+1):
        L=(g.random(n)<expit(.4*W+.5*lag)).astype(float); 
        if t>1: d[f"L{t}"]=np.where(al,L,np.nan)
        A=(g.random(n)<expit(.5*W+.4*L*(t>1)+.7*lag)).astype(float); d[f"A{t}"]=np.where(al,A,np.nan); lag=A
        C=(g.random(n)<expit(2+.5*W)).astype(float); d[f"C{t}"]=np.where(al,C,np.nan); al=al&(C==1)
        if ev:
            e=(g.random(n)<expit(-1.7+.4*W-.4*A)).astype(float); y=np.where(yp==1,1,np.where(al,e,np.nan)); d[f"Y{t}"]=y
            dd=al&(e==1); yp=np.where(dd,1.,yp); al&=~dd
    if not ev: d["Y"]=np.where(al,(g.random(n)<expit(-.4+.5*W+.4*A+.4*L)).astype(float),np.nan)
    d["w"]=g.uniform(.2,1.8,n); d["w"][::19]=0; d["id"]=np.arange(n)%200
    return pd.DataFrame(d)
def go(eng,n,ev,bound,folds,clus,plans,msm,**k):
    T=3; d=data(n,T,ev,seed=n+folds)
    kw=dict(outcome=[f"Y{t}" for t in range(1,T+1)] if ev else "Y",treatment=[f"A{t}" for t in range(1,T+1)],censoring=[f"C{t}" for t in range(1,T+1)],baseline=["W"],time_varying=[[]]+[[f"L{t}"] for t in range(2,T+1)])
    if clus: kw.update(weights="w",id="id")
    o=dict(n_folds=folds,g_bounds=bound,outcome_learner=GLM(),pseudo_learner=GLM(),treatment_learner=GLM(),simultaneous=False,random_state=2)
    return eng(plans,msm=msm,**({"reference":None} if msm else {"reference":list(plans)[0]}),**(o|k)).fit(d,**kw)
P={"n":(0,0,0),"e":(1,1,0),"a":(1,1,1)}
def dose(l,h,w): return np.column_stack([np.ones(len(w)),np.full(len(w),float(sum(P[str(l)]))),w.W])
M=MSM(design=dose,terms=("one","dose","W"),design_kind="known")
def mw(l,h,w): return np.exp(.3*w.W)*(1+sum(P[str(l)]))
ML=MSM(design=dose,terms=("one","dose","W"),design_kind="known",link="logit",weights=mw,weights_kind="known")
def show(name,f):
    global bad
    for k,r in rule(f).items():
        e=f[f"msm_regimen[{k}]"]; ok=abs(e.bound_ratio-r["R"])<1e-9 and abs(e.omission_reach-r["H"])<1e-8*(1+r["H"]) and (e.inference=="truncated_cumulative_plugin")==r["hold"]
        bad+=not ok; print(name,k,"R %.4f/%.4f H %.3f/%.3f"%(e.bound_ratio,r["R"],e.omission_reach,r["H"]),e.inference,"OK" if ok else "BAD",flush=True)
for eng in (LTMLE,SDR):
  for folds in (1,2):
    if eng is SDR and folds==1: continue
    for clus in (0,1):
      for m,nm in ((M,"id"),(ML,"logit")):
        for b in ((.12,1.),(.2,1.),"auto"):
          try: show(f"{eng.__name__} f{folds} c{clus} {nm} {b}",go(eng,5000,False,b,folds,clus,P,m))
          except Exception as x: print(eng.__name__,folds,clus,nm,b,type(x).__name__,str(x)[:150])
print("bad",bad)
