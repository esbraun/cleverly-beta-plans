"""G11.nodes4 restricted means: share of draws in which some regression that rmst('always', 5) reads (visits 1..h of horizons h = 1..4) is past .02. d = 2 for visits 1..4 (1 distinct column at visit 1 is still [W, L_1])."""
import sys,warnings,inspect,collections,numpy as np
sys.path.insert(0,"/home/user/cleverly-tmle"); warnings.simplefilter("ignore")
import cleverly.longitudinal.sequential as S
import tests.studies.full_refit_bootstrap_properties as F, tests.studies.canonical_full_refit_bootstrap as C
o=S.cross_fit_predictions; log=collections.defaultdict(dict); rep=[0]
def spy(l,design,target,weights,folds,*a,fit_mask=None,**k):
    v=inspect.currentframe().f_back.f_locals; w=np.asarray(weights,float)[fit_mask]; y=np.asarray(target,float)[fit_mask]
    if "horizon" in v and "plan" in v and v["plan"].label=="always": log[(v["horizon"],v["time"])][rep[0]]=(2/w.sum(),.5/max(min(y.sum(),(1-y).sum()),1e-9))
    return o(l,design,target,weights,folds,*a,fit_mask=fit_mask,**k)
S.cross_fit_predictions=spy
R=400
for group in ("derived_survival","boot_survival"):
    log.clear(); spec=dict(next(c for c in C.CELLS if c["group"]==group)); spec["bootstrap"]=0
    for i in range(R): rep[0]=i; res=F._fit(group,spec,i,F._sample(group,spec,i))
    A={k:np.array([v[i] for i in sorted(v)]) for k,v in sorted(log.items())}
    print("==",group,"n",spec["n"],"draws",R)
    for (h,t),a in A.items():
        if h==t: print("horizon",h,"visit",t,"d/m med %.4f past %.2f | d/4E med %.4f past %.2f"%(np.median(a[:,0]),np.mean(a[:,0]>.02),np.median(a[:,1]),np.mean(a[:,1]>.02)))
    past={h:np.any([(a>.02).any(1) for (g,t),a in A.items() if g==h],axis=0) for h in (1,2,3,4)}
    print("share of draws past: horizons 1-3 %.3f, horizons 1-4 %.3f"%(np.mean(past[1]|past[2]|past[3]),np.mean(past[1]|past[2]|past[3]|past[4])))
    e=res.rmst("always",5); print("label now:",e.support.label,"| members' records before the target check:",[res[f'risk_regimen[always @ t={h}]'].support.label+"/"+str(res[f'risk_regimen[always @ t={h}]'].support.row_record is not None) for h in (1,2,3,4)])
