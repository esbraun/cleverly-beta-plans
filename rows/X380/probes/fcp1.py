import sys,os; os.environ["OPENBLAS_NUM_THREADS"]="1"; sys.path[:0]=[os.path.dirname(os.path.abspath(__file__)),'.']
import numpy as np
from joblib import Parallel, delayed
from fcp import S
def run(key,x):
    import cand,proto,trans,warnings; warnings.simplefilter("ignore"); from tests.studies import few_cluster_point_estimands as S
    fit,option,name,J=key; cand.ACTIVE={k:cand.MODES[k] for k in ("main","none","T0")}; cand.ACTIVE["P"]=(proto.transport,0); cand.OUT.clear()
    try: S.fit_result(fit,option,name,S.draw(name,J,option,S.draw_seed(name,option,J,x,"property")),J)
    except Exception: pass
    return key,x,[(o["modes"],o["stats"]) for o in cand.OUT]
K=[k for k in S.grid() if k[1]=="msm_identity" and k[0] in("tmle_stacked_known","tmle_stacked_estimated") and k[3]<=10]
out=Parallel(n_jobs=4)(delayed(run)(k,x) for k in K for x in range(12))
n=0
for k,x,o in out:
    for m,st in o:
        a,b,df=m["main"]["se"],m["P"]["se"],m["main"]["df"]; bad=(df>=2)&((b<.9*a)|(m["P"]["lost"]>.01))
        if bad.any() and n<8:
            n+=1; print(k,x,"df",df.round(1),*[(q,m[q]["se"].round(3).tolist()) for q in m],"lost",m["P"]["lost"].round(2),[(round(s["norm"],1),round(s["eig"],1),round(s["h"],4)) for s in st])
