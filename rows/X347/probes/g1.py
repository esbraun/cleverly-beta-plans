import sys; sys.path.insert(0,"/tmp/rev347")
from e import *
W=np.where
def D(w,a,c,**k): return pd.DataFrame(dict(W=w,A=a,**k,**{f"Y{i+1}":(c[:,i]>0).astype(int) for i in range(c.shape[1])}))
which=sys.argv[1]
if which=="skip":
    # nobody with W=1 takes A=1 but the rule asks for it; level 0 never has an event, level 1 (W=0) does
    for n1 in (0,):
        g=np.random.default_rng(3); n=800; w=g.integers(0,2,n); a=W(w==1,0,g.integers(0,2,n)); 
        c=panel(g,n,[W(a==1,.2,0.)]); print(pd.crosstab([w,a],c[:,0]))
        go("skip",D(w,a,c),{"rule":rule},"rule",[1],["Y1"])
        go("skip1s",D(w,a,c),{"rule":rule},"rule",[1],["Y1"],("off","drop"),targeting="one_step")
if which=="lim1":
    for u in (.6,.9):
      g=np.random.default_rng(5); n=800; w=g.integers(0,2,n); a=g.integers(0,2,n); f=a==w
      c=panel(g,n,[W(f,.3,.2),W(f,1,.2)])
      for al in ("iterative","one_step"):
        go(f"lim1 u{u} {al}",D(w,a,c),{"rule":rule},"rule",[1,2],["Y1","Y2"],("off","drop"),node_bounds={2:(0.,u)},targeting=al)
if which=="round":
    from collections import Counter
    C=Counter(); D_=0
    for s in range(60):
        g=np.random.default_rng(s); n=int(g.integers(150,400)); a=g.integers(0,2,n); x=g.normal(size=n)
        c=panel(g,n,[W(a==1,.13,.1),W(a==1,.21,.1),W(a==1,1,.1)]); d=pd.DataFrame(dict(W=x,A=a,**{f"Y{i+1}":(c[:,i]>0).astype(int) for i in range(3)}))
        for m in ("off","drop"):
            os.environ["X347"]=m
            r=mk({"trt":1,"ctl":0},"ctl",[3]).fit(d,outcome=["Y1","Y2","Y3"],treatment="A",baseline=["W"])
            e=r.estimates["risk_regimen[trt @ t=3]"]; C[(m,repr(e.psi),e.inference)]+=1
    for k,v in sorted(C.items()): print(k,v)
