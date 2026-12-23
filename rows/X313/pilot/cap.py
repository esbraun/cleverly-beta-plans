import sys; P='/home/user/cleverly-beta-plans/rows/X313/pilot/'; sys.path.insert(0,P); import numpy as np
from multiprocessing import Pool
from scipy.special import stdtrit
def go(law):
    src=open(P+'read.py').read(); mods={}
    for cap in (2,3,5):
        ns={'__name__':'x'}; exec(src.replace("np.clip(1 / np.maximum(e, 1e-12), 1, 2)",f"np.clip(1 / np.maximum(e, 1e-12), 1, {cap})"),ns); mods[cap]=ns
    out=[]; g,_=mods[2]['load'](f"/tmp/x313[fn]/fresh-{law}-*")
    for (k,n),rows in g.items():
        rows=rows[:6000]; E=np.array([x["err"] for x in rows])
        for cap,ns in mods.items():
            z=[ns['rules'](x) for x in rows]; c=np.array([a[1]["c"] for a in z]); v=np.array([a[0]["R+min"][0] for a in z]); d=np.maximum([a[0]["R+min"][1] for a in z],1); w=stdtrit(d,.975)*np.sqrt(v); h=abs(E)<=w
            f=lambda lo,hi: h[(c>=lo)&(c<hi)].mean()
            out.append(f"{law} {n} cap {cap}: cov {h.mean():.3f} SE/SD {np.sqrt(v.mean())/E.std():.3f} <1.3 {f(0,1.3):.3f} <2 {f(0,2):.3f} [2,3) {f(2,3):.3f}")
    return "\n".join(out)
with Pool(3) as p: print("\n".join(p.map(go,("site","site24","siteu"))))
