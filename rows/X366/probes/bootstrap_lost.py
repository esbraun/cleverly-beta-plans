"""Bootstrap reads of a fit whose replicates all, or partly, meet a weightless fold."""
import os, sys; sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "evidence-review"), os.getcwd()]
from base import *
folds=np.array([j for _,j in random_partition(n,10,seed=0)])
draws=np.array([np.random.default_rng(q).integers(n,size=n) for q in np.random.SeedSequence(0).spawn(30)])
def first(want):
    for i in range(20000):
        w=r.permutation(np.arange(n)<(12 if want=="all" else 30))
        if not w[folds].any(1).all(): continue
        ok=int(w[draws[:,folds]].any(2).all(1).sum())
        if (want=="all" and ok==0) or (want=="mixed" and 15<=ok<29): return w*1.,ok
for want in ("all","mixed"):
    w,ok=first(want)
    for kw in (dict(t="ey_obs"),dict(t="ate",targeting_scheme="fold"),dict(t="ate")):
        with warnings.catch_warnings(record=True) as c:
            warnings.simplefilter("always")
            try:
                b=fit(d.assign(w=w),cv_evaluation=True,n_folds=10,g_bounds=(.05,.95),n_bootstrap=30,n_jobs=1,**kw).single()
                q=b.bootstrap; t=kw["t"]; v=b.estimates[t]
                print(want,ok,kw,"psi",round(v.psi,4),"failed",q.n_failed,"finite",int(np.isfinite(q.draws[t]).sum()),"withheld",q.withheld_reason)
                try: print("   interval",q.interval(t).ci)
                except Exception as e: print("   interval",type(e).__name__,str(e)[:120])
                try: str(b.summary()); print("   summary ok")
                except Exception as e: print("   summary",type(e).__name__,str(e)[:120])
            except Exception as e: print(want,ok,kw,type(e).__name__,str(e)[:100])
