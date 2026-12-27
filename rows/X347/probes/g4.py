import sys; sys.path.insert(0,"/tmp/rev347")
from e import *
from collections import Counter
# rule treats a small stratum (W=1, 4%); treatment probability .3 there; level 0 event-free, level 1 has events
C=Counter(); ex_=[]
for s in range(60):
    g=np.random.default_rng(s); n=400; w=(g.random(n)<.03).astype(int); a=(g.random(n)<np.where(w==1,.15,.5)).astype(int)
    c=panel(g,n,[np.where(a==1,.1,0.)]); f=a==w
    d=pd.DataFrame(dict(W=w,A=a,Y1=(c[:,0]>0)*1)); 
    if (c[f,0]>0).any() or not w.any(): C["event"]+=1; continue
    lev1=bool((f&(a==1)).any()); row=[]
    for m in ("drop","iter"):
        os.environ["X347"]="drop"
        try: e=mk({"rule":rule},"rule",[1],m!="iter").fit(d,outcome=["Y1"],treatment="A",baseline=["W"]).estimates["risk_regimen[rule @ t=1]"]
        except Exception as x: row.append(type(x).__name__); continue
        row.append(e.inference)
        if m=="drop" and e.inference=="influence_curve" and len(ex_)<3: ex_.append((s,int(w.sum()),e.psi,tuple(map(float,e.ci)),e.support.label if e.support else None))
    C[(lev1,*row)]+=1
print(C); print(ex_)
