"""Labels that one-visit rule estimates read today, below 40 clusters, at and above their shipped floor."""
import sys,warnings,collections; warnings.simplefilter("ignore")
from joblib import Parallel,delayed
from tests.studies import few_cluster_point_estimands as S
from cleverly._inference_status import POINT_ESTIMAND_FLOORS as P
from cleverly._support_rows import CLUSTER_COUNTS
NINE={(f,k):P[f,k] for f in("tmle_in_sample","tmle_stacked","tmle_fold_evaluated") for k in("regime_mean","regime_contrast","learned_rule_mean","learned_rule_contrast_static") if P[f,k]<40}
pass
def one(fit,opt,keep,name,J,i):
    warnings.simplefilter("ignore")
    if not hasattr(S,"_full"): S._full=S.regimes
    if keep: S.regimes=lambda spec:[r for r in S._full(spec) if r.name in("treat","never") or keep=="all" or r.name==keep]
    f=S.draw(name,J,opt,S.draw_seed(name,opt,J,i,"property"))
    try: res=S.fit_result(fit,opt,name,f,J)
    except Exception as e: return [((S.PACKAGE_FAMILIES[S.family_of(fit)],"refused"),J,type(e).__name__)]
    out=[]
    for k,e in res.estimates.items():
        if "treat]" in k and "vs" not in k or "[never" in k: continue
        try: kind=S.declared_kind(opt,k)
        except Exception: continue
        out.append(((S.PACKAGE_FAMILIES[S.family_of(fit)],kind),J,str(e.support.label)))
    return out
fits=[f for f in S.CONFIGURATIONS if S.family_of(f)!="drtmle_known"]
jobs=[]
for fit in fits:
    for name in ("equal10","equal10_crd","unequal_arms"):
        if "regime" not in S.options_of(fit,name): continue
        for J in(9,15,20,30,39):
            for keep in("w1 > 0.0000","w1 > 0.8416","q 0"): jobs.append((fit,"regime",keep,name,J,0))
    for name in S.LAWS:
        if "learned_rule" in S.options_of(fit,name):
            for J in(30,39): jobs.append((fit,"learned_rule",None,name,J,0))
print(len(jobs),NINE)
c=collections.defaultdict(collections.Counter)
for part in Parallel(4)(delayed(one)(*j) for j in jobs):
    for k,J,l in part:
        if k[1]=="refused" or k in NINE and J>=NINE[k]: c[k][l]+=1
for k,v in sorted(c.items()): print(k,NINE.get(k),dict(v))
print({k:v for k,v in CLUSTER_COUNTS.items() if v<40})
