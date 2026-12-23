"""Per plan, node and horizon: d, m and Kish events over 20 draws of the primary (does the regression past the event limit govern?)."""
import os
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ[k]="1"
import importlib, sys, warnings, collections, inspect, numpy as np
sys.path.insert(0,"/home/user/cleverly-tmle"); warnings.simplefilter("ignore")
from tests.studies.evidence.registry import registered
import cleverly.estimators._nuisance as N
mods=[importlib.import_module("cleverly.longitudinal."+m) for m in ("sequential","hazard","pooled_hazards","hazard_backward")]
orig=N.cross_fit_predictions; log=collections.defaultdict(list)
def spy(l,design,target,weights,folds,*a,fit_mask=None,**k):
    f=inspect.currentframe().f_back; v=f.f_locals; w=np.asarray(weights,float)[fit_mask]; y=np.asarray(target,float)[fit_mask]
    if folds.n_folds==1 and type(l).__name__!="DummyClassifier" and y.min()>=0 and y.max()<=1:
        e=min((w*q).sum()**2/max((w*w*q).sum(),1e-12) for q in (y,1-y)); d=design.shape[1]
        p=v.get("plan"); key=(f.f_code.co_name,type(l).__name__,getattr(p,"label",None),v.get("time"),v.get("horizon"),v.get("cause"))
        log[key].append((d,w.sum()**2/(w*w).sum(),e))
    return orig(l,design,target,weights,folds,*a,fit_mask=fit_mask,**k)
for m in mods:
    if hasattr(m,"cross_fit_predictions"): m.cross_fit_predictions=spy
for slug in sys.argv[2:]:
    s=next(x for x in registered() if x.slug==slug); log.clear()
    importlib.import_module(s.runner_module).draw_and_fit(replicates=int(sys.argv[1]),n=s.n,n_jobs=1)
    print("==",slug,s.n)
    for k,v in sorted(log.items(),key=lambda x:str(x[0])):
        a=np.array(v); r=a[:,0]/4/np.maximum(a[:,2],1e-9)
        if np.median(r)>.0 or np.median(a[:,0]/a[:,1])>.015: print(k,"calls",len(a),"d",a[0,0],"m med %.0f E med %.1f min %.1f | d/4E med %.3f share past %.2f | d/m med %.4f"%(np.median(a[:,1]),np.median(a[:,2]),a[:,2].min(),np.median(r),np.mean(r>.02),np.median(a[:,0]/a[:,1])))
