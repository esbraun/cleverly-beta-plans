exec(open("routes.py").read().split("g=np.random")[0])
from cleverly.longitudinal import *
import cleverly.longitudinal as CL
g=np.random.default_rng(2); n=1200
def run(tag,f,modes=("off","drop"),names=None):
    for m in modes:
        os.environ["X347"]=m; t=time.time()
        try: r=f()
        except Exception as e: print("==",tag,m,"RAISED",type(e).__name__,str(e)[:400]); continue
        print("==",tag,m,"conv",[(k,f.hazard.converged) for k,f in r.fits.items() if f.hazard][:8],round(time.time()-t,1)); show("",r,names)
LR=lambda:LogisticRegression(C=1e3)
def mk(regs,ref=None,hz=(1,2),**k): return LTMLE(regs,**({} if ref is None else dict(reference=ref)),horizons=list(hz),simultaneous=False,random_state=0,n_folds=2,outcome_learner=k.pop("ol",LR()),treatment_learner=LR(),survival_model="hazard",**k)
w=g.integers(0,2,n); a=g.integers(0,2,n); f=a==w
def cr(h1,h2,h1b,h2b):
    c=np.zeros((n,2),int); alive=np.ones(n,bool)
    for k,(p,q) in enumerate(((h1,h2),(h1b,h2b))):
        u=g.random(n); c1=alive&(u<p); c2=alive&~c1&(u<p+q); c[c1,k:]=1; c[c2,k:]=2; alive&=~(c1|c2)
    return c
base=dict(W=w,A=a)
if which=="alone":
    y1=(g.random(n)<np.where(f,0,.2)).astype(int); y2=np.maximum(y1,(g.random(n)<np.where(f,.1,.2)).astype(int)); d=pd.DataFrame(dict(base,Y1=y1,Y2=y2))
    for R in ({"rule":rule,"ctl":0},{"ctl":0}): run("alone",lambda:mk(R,"ctl").fit(d,outcome=["Y1","Y2"],treatment="A",baseline=["W"]),("drop",))
if which in("cr0","crfull"):
    c=cr(np.where(f,0,.1),np.where(f,.1,.1),np.where(f,0,.1),np.where(f,.1,.1)) if which=="cr0" else cr(np.where(f,.1,.1),np.where(f,.1,.1),np.where(f,.4,.1),np.where(f,.6,.1))
    d=pd.DataFrame(dict(base,**{f"Y{k+1}_{j}":(c[:,k]==j).astype(int) for k in (0,1) for j in (1,2)}))
    run(which,lambda:mk({"rule":rule,"ctl":0},"ctl").fit(d,outcome={"c1":["Y1_1","Y2_1"],"c2":["Y1_2","Y2_2"]},treatment="A",baseline=["W"]))
if which=="multi":
    a2=g.integers(0,2,n); f2=f&(a2==w); e1=g.random(n)<np.where(f,0,.15); e2=~e1&(g.random(n)<np.where(f2,0,.15)); d=pd.DataFrame(dict(W=w,A1=a,A2=np.where(e1,np.nan,a2),Y1=e1.astype(int),Y2=(e1|e2).astype(int)))
    fn=lambda h: np.asarray(h["W"]).astype(int)
    r2=DynamicRegimen("rule",(fn,fn),rule_kind="known")
    run("multi",lambda:mk({"rule":r2,"ctl":(0,0)},"ctl").fit(d,outcome=["Y1","Y2"],treatment=["A1","A2"],baseline=["W"]))
if which=="tv":
    L=(g.random(n)<.5).astype(int); e1=g.random(n)<np.where(f,0,.2); e2=~e1&(g.random(n)<np.where(f,0,.2)); d=pd.DataFrame(dict(base,L=L,Y1=e1.astype(int),Y2=(e1|e2).astype(int)))
    d.loc[d.Y1==1,"L"]=np.nan
    run("tv",lambda:mk({"rule":rule,"ctl":0},"ctl",targeting="one_step",pseudo_learner=LinearRegression()).fit(d,outcome=["Y1","Y2"],treatment="A",baseline=["W"],time_varying=[[],["L"]]))
if which=="msm":
    from cleverly.longitudinal import RegimenMSM
    y1=(g.random(n)<np.where(f,0,.2)).astype(int); y2=np.maximum(y1,(g.random(n)<np.where(f,0,.2)).astype(int)); d=pd.DataFrame(dict(base,Y1=y1,Y2=y2))
    import inspect; print(inspect.signature(RegimenMSM))
if which=="extra":
    y1=(g.random(n)<np.where(f,0,.2)).astype(int); y2=np.maximum(y1,(g.random(n)<np.where(f,.1,.2)).astype(int)); d=pd.DataFrame(dict(base,Y1=y1,Y2=y2))
    F=lambda **k:(lambda:mk({"rule":rule,"ctl":0},"ctl",**k).fit(d,outcome=["Y1","Y2"],treatment="A",baseline=["W"]))
    run("repeats",F(repeats=2)); run("isotonic",F(isotonic=True)); run("pw",F(variance="policy_weighted"),("drop",))
    run("best",F(iterate="best",stopping="scaled_var"),("drop",)); run("sbound",F(step_bound=.1),("drop",))
    for m in ("off","drop"):
        os.environ["X347"]=m; r=F()()
        for nm in ("rmst","rmtl"):
            try: x=getattr(r,nm)("rule",2); print(m,nm,x.psi,x.plugin_std_error,x.inference)
            except Exception as e: print(m,nm,type(e).__name__,str(e)[:300])
