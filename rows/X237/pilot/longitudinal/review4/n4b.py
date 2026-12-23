"""G11.nodes4 percentile cells (boot_survival, n = 1,000): d/m and d/(4E) by horizon on plan 1, 20 draws; d = 2, the columns MarkovCellMeans fits."""
import sys,warnings,inspect,collections,numpy as np
sys.path.insert(0,"/home/user/cleverly-tmle"); warnings.simplefilter("ignore")
import cleverly.longitudinal.sequential as S
import tests.studies.full_refit_bootstrap_properties as F, tests.studies.canonical_full_refit_bootstrap as C
o=S.cross_fit_predictions; log=collections.defaultdict(list)
def spy(l,design,target,weights,folds,*a,fit_mask=None,**k):
    v=inspect.currentframe().f_back.f_locals; w=np.asarray(weights,float)[fit_mask]; y=np.asarray(target,float)[fit_mask]
    if "horizon" in v and "plan" in v: log[(v["plan"].label,v["horizon"],v["time"])].append((w.sum(),min(y.sum(),(1-y).sum())))
    return o(l,design,target,weights,folds,*a,fit_mask=fit_mask,**k)
S.cross_fit_predictions=spy
spec=dict(next(c for c in C.CELLS if c["group"]=="boot_survival")); spec["bootstrap"]=0
print([ (c["label"],c["n"]) for c in C.CELLS if c["group"]=="boot_survival"])
for i in range(500): F._fit("boot_survival",spec,i,F._sample("boot_survival",spec,i))
for k,v in [(k,v) for k,v in sorted(log.items(),key=str) if k[0]=="always" and k[1]==k[2]]:
    a=np.array(v); print(*k,"draws",len(a),"E median %.1f, 0.5%% quantile %.1f, share below 2 events %.4f; rows 0.5%% quantile %.0f"%(np.median(a[:,1]),np.quantile(a[:,1],.005),np.mean(a[:,1]<2),np.quantile(a[:,0],.005)))
