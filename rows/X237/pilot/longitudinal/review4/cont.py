"""Continuation fits of the G63 rows by plan and node k (read by horizons above k): kish E over persons-visits as who.py, 6 draws of the primary."""
import sys,warnings,inspect,collections,importlib,numpy as np
sys.path.insert(0,"/home/user/cleverly-tmle"); warnings.simplefilter("ignore")
from tests.studies.evidence.registry import registered
import cleverly.longitudinal.hazard_backward as H
o=H.cross_fit_predictions; log=collections.defaultdict(list)
def spy(l,design,target,weights,folds,*a,fit_mask=None,**k):
    f=inspect.currentframe().f_back; g=f.f_back.f_locals
    if f.f_code.co_name=="fit_continuation" and folds.n_folds==1:
        w=np.asarray(weights,float)[fit_mask]; y=np.asarray(target,float)[fit_mask]; e=min((w*q).sum()**2/max((w*w*q).sum(),1e-12) for q in (y,1-y))
        log[(g["label"],"node",g["k"],"cause",f.f_locals["label"])].append((design.shape[1],f.f_locals["n_later"],e))
    return o(l,design,target,weights,folds,*a,fit_mask=fit_mask,**k)
H.cross_fit_predictions=spy
for slug in sys.argv[1:]:
    s=next(x for x in registered() if x.slug==slug); log.clear()
    importlib.import_module(s.runner_module).draw_and_fit(replicates=6,n=s.n,n_jobs=1); print("==",slug,s.n)
    for key,v in sorted(log.items(),key=str):
        a=np.array(v); r=(a[:,0]-1)/4/a[:,2]; print(*key,"| calls",len(a),"columns less one",a[0,0]-1,"later visits",a[0,1],"E med %.0f min %.0f | d/4E med %.4f past %.2f"%(np.median(a[:,2]),a[:,2].min(),np.median(r),np.mean(r>.02)))
