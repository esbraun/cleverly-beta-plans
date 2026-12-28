"""replay.py D module...: replay the first D committed draws of each scenario and count the fits that carry an event-free cell."""
import os,sys,time; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1")
sys.path[:0]=["/home/user/cleverly-tmle"]
import warnings; warnings.simplefilter("ignore")
import importlib,cleverly.longitudinal.estimator as est
SEEN=[]; ship=est.boundary_loadings
def hook(levels,**k):
    out=ship(levels,**k); SEEN.append([] if out is None else [n.units for n in out.nodes]); return out
est.boundary_loadings=hook
D=int(sys.argv[1])
for name in sys.argv[2:]:
    m=importlib.import_module("tests.studies."+name); n=getattr(m,"PRIMARY_N",None) or m.STUDY.n
    SC=getattr(m,"SCENARIOS",None) or [getattr(m,"SCENARIO","primary")]
    for s in list(SC):
        t0=time.time(); SEEN.clear(); bad=""; k=0
        for r in range(D):
            if time.time()-t0>40: break
            fr,_=m.draw_scenario(s,n,r); ok=False
            f=getattr(m,"fit",None) or getattr(m,"fit_cleverly",None)
            for a in ((s,fr),(fr,s),(fr,)):
                try: f(*a); ok=True; break
                except Exception as x: bad=type(x).__name__+str(x)[:60]
            k+=ok
        h=[x for x in SEEN if x]
        print(f"{name} {s}: draws {k}, supplement calls {len(SEEN)}, with a cell {len(h)}, fewest units {min([min(x) for x in h],default='-')} {'' if k else bad}",flush=True)
