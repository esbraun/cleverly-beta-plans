"""One replicate of each registered in-sample longitudinal primary: d and m of every node regression."""
import os,sys
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ[k]="1"
import importlib, warnings, json, signal
import numpy as np
from cleverly._support import registered_rows
from tests.studies.evidence.registry import registered
import cleverly.estimators._nuisance as N
rows=[r for r in registered_rows() if r.key.kind!="point" and "in_sample" in r.key.splitting]
named={}
for r in rows:
    for s in r.evidence: named.setdefault(s,[]).append(r.id)
studies=[s for s in registered() if s.slug in named]
log=[]
mods=[importlib.import_module("cleverly.longitudinal."+m) for m in ("sequential","hazard","pooled_hazards","hazard_backward","structural","frequency")]
orig=N.cross_fit_predictions
def spy(learner,design,target,weights,folds,*a,fit_mask=None,**k):
    if folds.is_single if hasattr(folds,"is_single") else True:
        role="?"
        from inspect import currentframe
        f=currentframe().f_back; fn=f.f_code.co_name
        w=np.asarray(weights,float); w=w[fit_mask] if fit_mask is not None else w; w=w[w>0]
        n=len(design) if hasattr(design,"__len__") else design.shape[0]
        yy=np.asarray(target,float); mk=np.asarray(fit_mask) if fit_mask is not None else np.ones(n,bool); wt=np.asarray(weights,float)[mk]; yy=yy[mk]; g01=np.nanmin(yy)>=0 and np.nanmax(yy)<=1; ks=w.sum()/(w**2).sum(); E=float(min((wt*yy).sum(),(wt*(1-yy)).sum())*ks) if g01 else None; log.append((fn,design.shape[1],float(w.sum()**2/(w**2).sum()),type(learner).__name__,E))
    return orig(learner,design,target,weights,folds,*a,fit_mask=fit_mask,**k)
for m in mods:
    if hasattr(m,"cross_fit_predictions"): m.cross_fit_predictions=spy
i=int(sys.argv[1]); s=studies[i] if i<len(studies) else None
if s is None: print(len(studies)); sys.exit()
signal.alarm(1200)
warnings.simplefilter("ignore")
try:
    importlib.import_module(s.runner_module).draw_and_fit(replicates=1,n=s.n,n_jobs=1)
    err=""
except BaseException as e: err=f"{type(e).__name__}: {e}"[:150]
ev={}
for fn,d,m,l,E in log:
    if fn in("_fit_node_regression","fit_hazards","_fit_pooled_hazards","fit_continuation") and l!="DummyClassifier" and E is not None:
        k=fn+"/"+l; r=d/max(4*E,1e-9) if E>0 else -1
        if k not in ev or r>ev[k][0]: ev[k]=(round(r,4),d,round(m),round(E,1))
print(json.dumps(dict(slug=s.slug,n=s.n,ev=ev,err=err)))
