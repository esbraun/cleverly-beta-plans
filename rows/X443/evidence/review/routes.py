import warnings, numpy as np, pickle; warnings.simplefilter("ignore")
from dataclasses import replace
from tests.unit.test_level_bound import spaced
from tests.unit.test_constant_level import _event_paths
from cleverly.inference import Transform
from cleverly.inference.results import transform_estimate, linear_functional, smooth_contrast
T=Transform.range_logit(-1,1)
unit,at=spaced.__wrapped__()
print([ (k,p.scale,p.bounds,p._before_level is not None and bool(p._before_level),p.inference,p._level_loss) for k,p in unit.estimates.items()])
def tryit(l,f):
    try:
        p=f(); print(l,round(p.psi,5),p.supplies_inference,p.inference,p._level_loss,(tuple(np.round(p.ci,5)) if p.supplies_inference else None))
    except Exception as e: print(l,type(e).__name__,str(e)[:140])
def routes(tag,r):
    print("##",tag)
    K=list(r.estimates)
    ts=sorted({k.split('@ t=')[1] for k in K if k.startswith('risk_')})
    for pre in ("risk_regimen","rmst_regimen","rmtl_regimen","survival_regimen"):
        ks=[k for k in K if k.startswith(pre) and ' vs ' not in k]
        for t in sorted({k.split('@ ')[1] for k in ks}):
            n=[k for k in ks if k.split('@ ')[1]==t]
            if len(n)!=2: continue
            tryit(f"{pre} {t} direct",lambda:r.contrast(lambda x:x[0]-x[1],n))
            tryit(f"{pre} {t} compl ",lambda:r.contrast(lambda x:(1-x[1])-(1-x[0]),n))
            tryit(f"{pre} {t} ratio ",lambda:r.contrast(lambda x:x[0]/x[1],n,scale='ratio'))
            tryit(f"{pre} {t} scale-level",lambda:r.contrast(lambda x:x[0]-x[1],n,scale='level'))
            tryit(f"{pre} {t} no scale/T",lambda:r.contrast(lambda x:x[0]-x[1],n,transform=T))
    for k in K:
        if ' vs ' in k: tryit("ident "+k,lambda:r.contrast(lambda x:x[0],[k])); tryit("neg   "+k,lambda:r.contrast(lambda x:-x[0],[k]))
routes("unit",unit)
bad={k:(replace(p,inference="constant_node_plugin",_level_loss=None) if p.components and p._level_loss else p) for k,p in unit.estimates.items()}
routes("held",replace(unit,estimates=bad))
routes("half",at(.5))
