from e import *
from collections import Counter
# weighted static limit 1: which intervals print, any 2.4-style skip candidates
C=Counter(); ex_=[]
for s in range(60):
    g=np.random.default_rng(s); n=int(g.integers(150,400)); a=g.integers(0,2,n); x=g.normal(size=n)
    c=panel(g,n,[np.where(a==1,.13,.1),np.where(a==1,.21,.1),np.where(a==1,1,.1)])
    d=pd.DataFrame(dict(W=x,A=a,wt=g.uniform(.5,2,n),**{f"Y{i+1}":(c[:,i]>0).astype(int) for i in range(3)}))
    for m in ("iter",):
        os.environ["X347"]="off"
        r=mk({"trt":1,"ctl":0},"ctl",[3],False).fit(d,outcome=["Y1","Y2","Y3"],treatment="A",baseline=["W"],weights="wt")
        for k in ("risk_regimen[trt @ t=3]","ate_regimen[trt vs ctl @ t=3]"):
            e=r.estimates[k]; C[(m,k,e.inference)]+=1
            if e.inference=="influence_curve" and len(ex_)<4: ex_.append((s,k,repr(e.psi),tuple(map(float,e.ci)),e.support.label))
for k,v in sorted(C.items()): print(k,v)
print(*ex_,sep="\n")
