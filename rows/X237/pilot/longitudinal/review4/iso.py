"""G31.isotonic: E, d/m and d/(4E) of each node regression in the gated cell isotonic_t2 at its own n, 20 draws (labels by plan, node, horizon)."""
import sys, warnings, inspect, collections, numpy as np
sys.path.insert(0,"/home/user/cleverly-tmle"); warnings.simplefilter("ignore")
import cleverly.longitudinal.sequential as S, tests.studies.point_survival_curve_properties as P
orig=S.cross_fit_predictions; log=collections.defaultdict(list)
def spy(l,design,target,weights,folds,*a,fit_mask=None,**k):
    f=inspect.currentframe().f_back; v=f.f_locals; w=np.asarray(weights,float)[fit_mask]; y=np.asarray(target,float)[fit_mask]
    if f.f_code.co_name=="_fit_node_regression":
        e=min((w*q).sum()**2/(w*w*q).sum() for q in (y,1-y))
        log[(v["plan"].label,v["time"],v["horizon"])].append((design.shape[1],0,w.sum()**2/(w*w).sum(),e))
    return orig(l,design,target,weights,folds,*a,fit_mask=fit_mask,**k)
S.cross_fit_predictions=spy
n=next(x[3] for x in P.FIT_SETS if x[-1]=="isotonic_t2") if hasattr(P,"FIT_SETS") else int(sys.argv[1])
print("isotonic_t2 n =",n)
for i in range(20): P.fit_label("isotonic_t2",P.draw("isotonic_t2",n,1000+i))
for k,v in sorted(log.items()):
    a=np.array(v); r=a[:,0]/4/a[:,3]; print(k,"offered",a[0,0],"m med %.0f E med %.0f min %.0f d/m med %.4f d/4E med %.4f max %.4f past(events) %.2f past(rows) %.2f"%(np.median(a[:,2]),np.median(a[:,3]),a[:,3].min(),np.median(a[:,0]/a[:,2]),np.median(r),r.max(),np.mean(r>.02),np.mean(a[:,0]/a[:,2]>.02)))
