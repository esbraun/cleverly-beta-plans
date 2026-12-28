"""Few-cluster survival designs of few-cluster-longitudinal-designs: how often a cell is flagged, and the standard error of the new rule over today's."""
import sys,warnings,collections; sys.path[:0]=["/tmp/x353/er","/tmp/x353","/home/user/cleverly-tmle"]; warnings.simplefilter("ignore")
import numpy as np, proto5 as P
from tests.studies import clustered_panel_laws as law, few_cluster_longitudinal_designs as S
from joblib import Parallel,delayed
def one(name,J,seed):
    warnings.simplefilter("ignore"); d=law.DESIGNS_BY_NAME[name]; x=law.draw(d,J,"equal40",seed); out=[]
    try:
        for k in ("ship","new"):
            P.use(k); r=S.fit_draw(d,x,J,"ltmle_in_sample","known"); r=getattr(r,"result",r); r=r[0] if isinstance(r,tuple) else r
            out.append({n:(e.node is not None,e.std_error if e.supplies_inference else np.nan) for n,e in r.estimates.items()})
    except Exception as e: return name,J,type(e).__name__+str(e)[:80]
    return name,J,[(out[0][n][0],out[1][n][1]/out[0][n][1]) for n in out[0]]
jobs=[(n,J,s) for n,J in (("k2_l2_none_survival",7),("k2_l2_censored_survival",7),("k3_l2_none_survival",9),("k2_l3_none_competing",9),("k3_l3_none_survival",16),("k3_l3_censored_survival",40)) for s in range(int(sys.argv[1]))]
R=Parallel(4)(delayed(one)(*j) for j in jobs)
for k in dict.fromkeys((a,b) for a,b,_ in R):
    x=[r for a,b,r in R if (a,b)==k]; bad=[r for r in x if isinstance(r,str)]; v=[e for r in x if not isinstance(r,str) for e in r]; f=[q for a,q in v if a and np.isfinite(q)]
    print(k,"draws",len(x)-len(bad),"flagged estimates",f"{np.mean([a for a,_ in v]) if v else 0:.3f}","SE ratio there: median",np.round(np.median(f),2) if f else "-","max",np.round(max(f),2) if f else "-",bad[:1],flush=True)
