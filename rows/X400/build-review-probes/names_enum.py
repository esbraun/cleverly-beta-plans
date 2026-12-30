import sys,warnings,itertools,collections; warnings.simplefilter("ignore")
import numpy as np,pandas as pd
from sklearn.linear_model import LinearRegression as L,LogisticRegression as G
from cleverly.estimators import TMLE,AdaptiveIPTW,DRTMLE
from cleverly.exceptions import DataError
from cleverly.interventions import Static,Incremental,Shift
seed=int(sys.argv[1]); r=np.random.default_rng(seed)
d=np.random.default_rng(1); n=500
x=d.normal(size=n);s=d.integers(0,2,n);a=d.integers(0,2,n);t=d.integers(0,3,n)
f=pd.DataFrame(dict(y=(x+a+s+d.normal(size=n)>1).astype(int),x=x,S=s,a=a,D=x+d.normal(size=n)))
pool=["a","b","a vs b","b vs a","a][S=1","a vs b][S=0","b][S=1","b vs a][S=1","a][S=9","c vs a","c"]
def names(stem_level,stem_con,labs,ref,strata):
    out=[]
    if stem_level: out+=[f"{stem_level}[{l}]" for l in labs]
    for c in stem_con: out+=[f"{c}[{l} vs {ref}]" for l in labs if l!=ref]
    if strata: out=out+[f"{m}[S={k}]" for k in (0,1) for m in out]
    return out
C=collections.Counter(); bad=[]
import time; t0=time.time(); 
while time.time()-t0<50:
    kind=r.choice(["regime","regimeA","ipsi","arm","policy","armDR"]); strata=bool(r.integers(0,2)); m=3 if kind in("arm","armDR") else int(r.integers(2,5))
    labs=[str(v) for v in r.choice(pool,m,replace=False)]; ref=labs[r.integers(m)]
    want=int(r.integers(1,4)); lv=bool(want&1); ct=bool(want&2)
    kw=dict(treatment_learner=G(),cross_fit=False,random_state=1,simultaneous=False,reference=ref); g=f; tr="a"; cls=TMLE
    if kind.startswith("regime"):
        st=("ey_regime",["ate_regime"]); kw["interventions"]=[Static(int(i%2),name=l) for i,l in enumerate(labs)]
        if kind=="regimeA": cls=AdaptiveIPTW
    elif kind=="ipsi": st=("ey_ipsi",["ate_ipsi"]); kw["incremental"]=[Incremental(1.+i,name=l) for i,l in enumerate(labs)]
    elif kind=="policy":
        st=("ey_policy",["ate_policy"]); kw["policies"]=[Shift(.1*i,cap=None,name=l) for i,l in enumerate(labs)]; tr="D"
    else:
        st=("ey",["ate","rr"]+(["att"] if kind=="arm" else [])); g=f.assign(t=np.array(labs)[t]); tr="t"; cls=TMLE if kind=="arm" else DRTMLE
    if cls is AdaptiveIPTW: kw["reduced_outcome_learner"]=L()
    elif kind=="policy": kw.update(outcome_learner=G()); 
    else: kw["outcome_learner"]=G()
    if cls is DRTMLE: kw["reduced_outcome_learner"]=L(); kw["reduced_treatment_learner"]=L()
    if kind=="policy": kw["treatment_learner"]=None; kw.pop("treatment_learner")
    est=([st[0]] if lv else [])+(st[1] if ct else [])
    if kind=="policy": 
        from cleverly.estimators import TMLE as _T
    exp=names(st[0] if lv else None,st[1] if ct else [],labs,ref,strata); clash=len(set(exp))<len(exp)
    cols=dict(outcome="y",treatment=tr,covariates=["x","S"],**({"strata":["S"]} if strata else {}))
    try:
        e=cls(estimands=tuple(est),**kw); e._planned_fits(g,**cols) ; got=False
    except DataError as z:
        got="Duplicate parameter" in str(z)
        if not got: C["other:"+kind+":"+str(z)[:90]]+=1; continue
    except Exception as z: C["other:"+kind+":"+type(z).__name__+str(z)[:90]]+=1; continue
    C[(str(kind),strata,"clash" if clash else "ok",got==clash)]+=1
    if got!=clash: bad.append((str(kind),labs,ref,est,strata,clash))
    if not got and r.random()<.12 and kind!="policy":
        with np.errstate(all="ignore"): res=e.fit(g,**cols).single()
        C["fit "+str(kind)+str(set(res.estimates)==set(exp))]+=1
        if set(res.estimates)!=set(exp): bad.append(("FIT",str(kind),labs,ref,est,strata,sorted(set(exp)^set(res.estimates))[:4]))
for k,v in sorted(C.items(),key=str): print(k,v)
print("bad",len(bad)); [print(b) for b in bad[:12]]
