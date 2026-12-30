import os,sys,time; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1"); sys.path.insert(0,os.getcwd())
import warnings; warnings.simplefilter("ignore")
import cleverly.longitudinal.estimator as est
SEEN=[]; ship=est.boundary_loadings
def hook(levels,**k):
    out=ship(levels,**k); SEEN.append([] if out is None else [n.units for n in out.nodes]); return out
est.boundary_loadings=hook
from tests.studies import few_cluster_crossfit_ltmle as x, few_cluster_arm_means_ltmle as a, few_cluster_floor_ltmle as f, cluster_mass_concentration as m
def rep(name,fn,n=40,cap=40):
    SEEN.clear(); k=0; bad=[]; t=time.time()
    for r in range(n):
        if time.time()-t>cap: break
        try: fn(r); k+=1
        except Exception as e: bad.append(type(e).__name__+str(e)[:80])
    h=[s for s in SEEN if s]; print(name,"draws",k,"calls",len(SEEN),"flagged",len(h),set(bad),flush=True)
print(a.grid(), f.grid())
for s,c in [g for g in a.grid() if g[1]<=8]: rep(f"arm {s} {c}",lambda r:a.fit_estimates(a.draw(s,c,a.draw_seed(s,c,r))[0],c))
for s,c in [g for g in f.grid() if g[1]<=8]: rep(f"floor {s} {c}",lambda r:f.fit_estimate(f.draw(s,c,f.draw_seed(s,c,r))[0],c))
for s in ("equal","unequal"):
    try: rep(f"cross {s} 10",lambda r:x.fit_cleverly(x.draw(s,10,r)[0]))
    except Exception as e: print(e)
for c in m._cells():
    if "ltmle" in (str(c)).lower() : rep("mass "+str(getattr(c,'name',c))[:40],lambda r:m.one_rep(c,r),n=15,cap=15)
