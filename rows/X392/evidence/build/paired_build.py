"""Reuse the original draws, without installing either prototype."""
import sys, types, warnings, json
from collections import Counter
from pathlib import Path
import cleverly
assert Path(cleverly.__file__).is_relative_to(Path.cwd())
tree=Path.cwd().name
out=Path(__file__).resolve().parent
root=out.parents[1]
review=root/"independent-plan-review"
sys.path[:0]=[str(root/"probes"),str(review)]
from small import draw,sample,Fixed,fit,LogisticRegression
import numpy as np
import pandas as pd
from scipy.special import expit
warnings.simplefilter("ignore")
h=sys.modules["h"]=types.ModuleType("h")
src=(review/"h.py").read_text()
exec(src[:src.index("def rule")]+src[src.index("def fit"):src.index("def modes")],h.__dict__)
from laws import LAWS
six={}
exec((review/"scope.py").read_text().split("def one")[0],six)
src=(root/"probes/events.py").read_text()
exec(src[src.index("def events"):src.index("if __name__")])
def one(name,n,j,P):
    if name in LAWS:
        data,_=LAWS[name](np.random.default_rng([7392,sum(map(ord,name)),n,j]),n)
        return h.fit(data,P)
    if name.startswith("review"):
        rng=np.random.default_rng([555 if n>=2000 else 556,n,j])
        i=rng.integers(6,size=n)
        a=rng.integers(2,size=n)
        data=pd.DataFrame(dict(S=six["s"][i],A=a,Y=rng.binomial(1,six["q"][i,a]),p0=.5,p1=.5))
        return h.fit(data,P,learner=six["Fx"]() if name=="reviewFx" else LogisticRegression())
    if name in ("scope","random"):
        data,learner=draw(j,n,name=="random"),Fixed()
    else:
        data,learner=(events(j) if name=="events" else sample(j,n)),LogisticRegression()
    z=fit(data,True,P,learner)
    return list(z.estimates.values()) if P else [b for _,_,b in z.rows()]
def calc(name,n,R,P):
    records=[]
    for j in range(R):
        try:rows=one(name,n,j,P)
        except Exception as exc:
            records.append(type(exc).__name__)
            continue
        records.append([(float(x.psi).hex(),bool(x.supplies_inference),x.support.label) for x in rows])
    return json.loads(json.dumps(records))
cases=[("plan",n,30) for n in (600,120,80)]+[(name,n,150) for name in ("scope","random") for n in (40,120,600)]
cases+=[("events",200,150),("reviewFx",120,150),("reviewLR",120,150),("reviewLR",600,100)]
cases+=[(law,n,400) for law in LAWS if law!="cont" for n in (200,600)]
cases+=[("reviewFx",n,300) for n in (2000,6000)]
summary=Counter()
for name,n,R in cases:
    for P in (True,False):
        label=f"{name}-{n}-{'P' if P else 'A'}"
        def cache(t):return out.parents[4]/"scratch"/(t+label+".json")
        path=cache(tree)
        if not path.exists():
            path.write_text(json.dumps(calc(name,n,R,P)),newline="\n")
        data=json.loads(path.read_text())
        if tree=="base":
            print(label,len(data),flush=True)
            continue
        base=json.loads(cache("base").read_text())
        c=Counter()
        for x,y in zip(base,data,strict=True):
            if isinstance(x,str) or isinstance(y,str):
                c[str((x if isinstance(x,str) else "ok",y if isinstance(y,str) else "ok"))]+=1
                continue
            for a,b in zip(x,y,strict=True):
                assert a[0]==b[0],(label,a,b)
                c["points"]+=1
                c["label"]+=a[2]!=b[2]
                c["shown"]+=a[1]
                c["lost"]+=a[1] and not b[1]
                c["gain"]+=b[1] and not a[1]
        print(label,dict(c),flush=True)
        if name in LAWS:summary.update(c)
print("seven",dict(summary))
