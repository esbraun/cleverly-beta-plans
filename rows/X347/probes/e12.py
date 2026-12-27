from e import *
g=np.random.default_rng(1); n=1000; w=g.integers(0,2,n); a=g.integers(0,2,n); f=a==w
def sh(tag,x):
    try: ci=tuple(np.round(x.ci,4))
    except Exception: ci=None
    print(" ",tag,round(x.psi,5),"plug",round(x.plugin_std_error,5),ci,x.inference)
def fits(c,regs,lab):
    d=pd.DataFrame(dict(W=w,A=a,**{f"Y{k+1}":(c[:,k]>0)*1 for k in range(3)}))
    for m in ("off","drop","iter"):
        os.environ["X347"]="off" if m=="iter" else m
        r=mk(regs,"ctl",[1,2,3],m!="iter",n_bootstrap=(20 if m=="drop" else 0)).fit(d,outcome=["Y1","Y2","Y3"],treatment="A",baseline=["W"])
        print("==",lab,m); 
        for k in [k for k in regs if k!="ctl"]: sh("rmst3 "+k,r.rmst(k,3)); 
        for nm,e in r.estimates.items():
            if "t=1" in nm and "ctl @" not in nm: sh(nm,e)
        if m=="drop":
            B=r.bootstrap; print([x for x in dir(B) if not x.startswith("_")])
            for meth in ("interval","ci","percentile","intervals"):
                if hasattr(B,meth):
                    v=getattr(B,meth)
                    try: v=v() if callable(v) else v
                    except Exception as e: v=(type(e).__name__,str(e)[:200])
                    print("   ",meth,str(v)[:700])
c=panel(g,n,[np.where(f,0,.1),np.where(f,.1,.1),np.where(f,.1,.1)]); fits(c,{"rule":rule,"ctl":0},"rule, no event at visit 1")
c=panel(g,n,[np.where(a==1,0,.1),np.full(n,.1),np.full(n,.1)]); fits(c,{"trt":1,"ctl":0},"static, no event at visit 1")
