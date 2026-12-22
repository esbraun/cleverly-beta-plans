"""d/m of the in-sample fits of each licensing study, at its primary n and its smallest property n, with main's label."""
import warnings; warnings.simplefilter("ignore")
import os,sys,importlib,inspect,collections,time
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ[k]="1"
sys.path.insert(0,".")
import numpy as np
import cleverly, cleverly._support as S
from cleverly.inference.cluster import _arms_vary_by_cluster as gate
import cleverly.estimators
from tests.studies.evidence import registry as g
K=lambda w: float(w.sum()**2/(w**2).sum())
LOG=[]
orig=S.classify
def wrap(est,data,*a,**k):
    c=orig(est,data,*a,**k)
    try:
        if "in_sample" in str(c.key.splitting):
            w=np.ones(data.n) if data.weights is None else np.asarray(data.weights,float)
            obs=getattr(data,"observed",None); 
            y=np.asarray(data.outcome,float) if hasattr(data,"outcome") else np.asarray(data.y,float)
            o=np.isfinite(y)&(w>0)
            t=np.asarray(data.treatment if hasattr(data,"treatment") else data.a)
            p=(data.covariates if hasattr(data,"covariates") else data.w).shape[1]
            tt=1 if t.ndim==1 else t.shape[1]
            t1=t if t.ndim==1 else t[:,0]
            lev=np.unique(t1[o]); lev=lev[np.isfinite(lev.astype(float))]; disc=len(lev)<=6
            d=p+(len(lev)-1 if disc and tt==1 else tt)
            m=K(w[o]); arm=min(K(w[o&(t1==l)]) for l in lev) if disc else float("nan")
            LOG.append((c.row.id if c.row else None,d,p,m,arm,d/m,type(est.outcome_learner).__name__ if getattr(est,"outcome_learner",None) is not None else None,getattr(est,"outcome_by_arm",None),data.cluster is not None if hasattr(data,"cluster") else None))
    except Exception as e: LOG.append(("ERR",repr(e)[:200],dir(data)[-60:]))
    return c
def patch():
    for m in list(sys.modules.values()):
        if getattr(m,"__name__","").startswith("cleverly") and getattr(m,"classify",None) is orig: m.classify=wrap
if __name__=="__main__":
    slugs=[l[3:].split(" ")[0] for l in open("/tmp/x237-review4/rows.txt") if l.startswith("-- ")]
    patch(); t0=time.time()
    small={}
    for s in g.registered():
        if s.slug not in slugs: continue
        mod=importlib.import_module(s.runner_module); patch()
        if not(hasattr(mod,"fit_cleverly") and (hasattr(mod,"draw_scenario") or hasattr(mod,"draw_from_seed"))): print("MANUAL",s.slug,[n for n in dir(mod) if "draw" in n or "fit" in n]); continue
        for n in dict.fromkeys((s.n,500)):
          for sc in s.scenarios:
            LOG.clear()
            try:
                f=(mod.draw_from_seed(sc,n,4242) if hasattr(mod,"draw_from_seed") else mod.draw_scenario(sc,n,0))
                f=f[0] if isinstance(f,tuple) else f
                args=[f] if len([p for p in inspect.signature(mod.fit_cleverly).parameters.values() if p.default is p.empty])==1 else [f,sc]
                r=mod.fit_cleverly(*args)
                lab=collections.Counter()
                for k,v in getattr(r,"estimates",{}).items(): lab[(v.support.row,v.support.label)]+=1
            except Exception as e: lab=repr(e)[:160]
            for x in dict.fromkeys(LOG): print(s.slug,sc,n,"ERR" if x[0]=="ERR" else "",x if x[0]=="ERR" else f"row={x[0]} d={x[1]} p={x[2]} m={x[3]:.0f} arm={x[4]:.0f} d/m={x[5]:.4f} (p/arm={x[2]/x[4]:.4f}) Q={x[6]} byarm={x[7]} cl={x[8]}","PAST" if x[0]!="ERR" and x[5]>.02 else "")
            print("    ",s.slug,sc,n,dict(lab) if not isinstance(lab,str) else lab,flush=True)
            if time.time()-t0>540: sys.exit("time")
