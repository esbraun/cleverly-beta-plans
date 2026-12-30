import numpy as np
from collections import Counter
from tests.studies import hazard_time_varying_multinode_properties as p, adaptive_iptw_properties as q
import sys
if sys.argv[1]=="h":
    spec=[s for s in p.FIT_SETS]; 
    for s in spec:
        ks=p._payloads((s,),None); 
        if not any("n_1000" in c for c in p.cells_of(ks[0])): continue
        print(s,len(ks)); 
        out=Counter(); ids=set()
        for k in ks:
            f=p._draw(k); 
            for lab in("rule","policy"):
                ok=np.ones(len(f),bool); lv=[]
                for h in(1,2,3):
                    a=f[f"A{h}"].to_numpy(); y=f[f"Y{h}"].to_numpy().astype(float); lv.append(a)
                    if lab=="rule": ok&=a==((f["W1"] if h==1 else f[f"L{h}"])==1).to_numpy()
                    use=ok&np.isfinite(y)
                    for v,b in enumerate(lv,1):
                        for x in np.unique(b[use]):
                            z=y[use&(b==x)]
                            if np.ptp(z)==0 and np.ptp(y[use])>0: out[lab,"horizon",h,"visit",v,"level",x]+=1; ids.add((k[0][3],lab,h,v,x,len(z),z[0]))
        print(dict(out),sorted(ids,key=str)[:8])
else:
    ks=[k for k in q.payloads(None) if q.SCENES[k[0]].law=="pd" and "known" in str(q.cells_of(k))]
    c=Counter(); mn=10**9
    for k in ks:
        f=q._draw(k); f=f[0] if isinstance(f,tuple) else f; a=f["A"].to_numpy(); y=f["Y"].to_numpy(); d=(f["W1"].to_numpy()>0).astype(float)
        for b in(0,1):
            z=y[(a==d)&(a==b)&np.isfinite(y)]; mn=min(mn,len(z)); c["n"]+=1; c["flat"]+=np.ptp(z)==0
    print(len(ks),dict(c),"smallest level",mn,{k[0] for k in ks})
    others=Counter((q.SCENES[k[0]].law,k[0]) for k in q.payloads(None)); print(others)
