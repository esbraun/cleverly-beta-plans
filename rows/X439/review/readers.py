"""Every public reader of a mixed fit, with errors printed, and a digest of unmixed fits."""
import warnings,sys,hashlib,inspect
import numpy as np, pandas as pd
from three import *
import cleverly
from cleverly.estimators.serialize import dumps,loads
mode=sys.argv[1]
dd=d.iloc[:1500]
glm=GLM()
o=dict(random_state=1,simultaneous=False,n_draws=20)
def fit(pl,**k): return ParametricGFormula({a:DynamicRegimen(a,b) for a,b in pl.items()},**{**o,**k}).fit(dd,**roles)
if mode=="bits":
    warnings.simplefilter("always")
    cases={"static":(1,1,1),"P":(P,P,P),"TTT":(T,S,T),"T1":(T,1,1),"P1":(1,P,0)}
    for k,v in [*((k,{k:v}) for k,v in cases.items()),("all",cases)]:
        with warnings.catch_warnings(record=True) as ws:
            warnings.simplefilter("always"); r=fit(v)
        h=hashlib.sha256()
        for e in r.estimates: h.update(repr((e,r[e])).encode())
        for f in r.fits.values():
            for a in (f.influence_curve_scaled,f.cumulative,f.cumulative_unbounded,f.assignment,*[s.clever for s in f.steps]): h.update(np.asarray(a).tobytes())
            h.update(b"none" if f.cumulative_numerator is None else f.cumulative_numerator.tobytes()); h.update(repr(f.policy is None).encode())
        h.update(str(r.summary()).encode()); h.update(repr([str(w.message) for w in ws]).encode()); h.update(r.to_frame().to_csv().encode() if hasattr(r,'to_frame') else b'')
        print(k,h.hexdigest()[:20],len(ws))
else:
    r=fit(sets); print(r.summary()); 
    def walk(name,x):
        for a in dir(x):
            if a.startswith("_") or a in("save","refit"): continue
            try: v=getattr(x,a)
            except Exception as e: print(name,a,"ATTR",type(e).__name__,str(e)[:150]); continue
            if callable(v):
                try: req=[p for p in inspect.signature(v).parameters.values() if p.default is p.empty and p.kind in(0,1,3)]
                except Exception: continue
                if req: print(name,a,"needs",[p.name for p in req]); continue
                try: y=v(); print(name,a,"ok",type(y).__name__)
                except Exception as e: print(name,a,type(e).__name__,str(e)[:170])
    walk("r",r)
    w=getattr(r,"diagnostics",None)
    if w is not None and not callable(w): walk("diag",w)
