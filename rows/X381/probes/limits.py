from routes import *

def run():
    d=frame(pattern(1200,0.,1.))
    w=d.assign(wt=np.where(d.index%12==0,0.,1.+d.index%3))
    (f,data,_),kw=capture(w,design=dict(weights="wt"))
    for v in (0.,1e18):
        sc=np.where(w.wt==0,v,w.S)
        for fn,label in [(base,"base"),(trial,"unit")]:
            try:
                a=fn(f,data,{"S":sc},**kw)
                print(v,label,a[slope].psi,a[slope].plugin_std_error,a.span)
            except Exception as err: print(v,label,str(err)[:85])
    (f,data,_),kw=capture(d)
    for eps in (1e-4,1e-6,1e-8,0.):
        for u in (1e-12,1.,1e12):
            sc=u*(1+eps*d.S.to_numpy())
            try:
                a=trial(f,data,{"S":sc},**kw)
                print("spread",eps,u,a.span["rank"],a[slope].psi*eps*u,a[slope].plugin_std_error*eps*u,a.status)
            except Exception as err: print(eps,u,str(err)[:90])
    print("ordinary log checks",flush=True)
    for n in (240,800):
        seen=0
        for i in range(20):
            d=frame(pattern(n,0.,1.),seed=i)
            d=d.assign(S=.15+.25*d.W,Z=.08+.22*d.W**2+.02*d.S)
            try:
                args,kw=capture(d,cross_fit=True,n_folds=3,scale="log_ratio")
                a=base(*args,**kw)
            except Exception: continue
            if a.status!="supported": continue
            seen+=1
            try:
                risk=trial(*args,**kw)
                b=cal(*args,**kw)
                for (_,k,e),(_,_,r),(_,_,h) in zip(a.rows(),risk.rows(),b.rows()):
                    p=h if k.startswith("calibration") else r
                    if e.support.label!=p.support.label or e.supplies_inference!=p.supplies_inference:
                        print("change",n,i,k,e.support.label,e.inference,p.support.label,p.inference,
                              e.psi,e.plugin_std_error,p.psi,p.plugin_std_error,p.support.reason[:120],flush=True)
            except Exception as err: print("lost",n,i,str(err)[:140],flush=True)
        print(n,seen,"supported at base",flush=True)

if __name__=="__main__":
    run()
