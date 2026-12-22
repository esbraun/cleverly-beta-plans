import warnings; warnings.simplefilter("ignore")
import sys; sys.path.insert(0,"."); sys.path.insert(0,"/tmp/x237-review4")
import importlib,numpy as np, inspect
import sweep as W, cleverly._support as S
from tests.studies.evidence import registry as g
from sklearn.pipeline import Pipeline
SEEN={}
o=S.classify
def w2(est,data,*a,**k):
    c=o(est,data,*a,**k)
    if "in_sample" in str(c.key.splitting):
        q=getattr(est,"outcome_learner",None); SEEN.setdefault((c.row.id if c.row else None),(q,data.w.shape[1] if hasattr(data,"w") else None,getattr(est,"outcome_by_arm",None)))
    return c
for m in list(sys.modules.values()):
    if getattr(m,"__name__","").startswith("cleverly") and getattr(m,"classify",None) is o: m.classify=w2
for slug in "ctmle-oat-per-arm ctmle-oat-per-arm-strata-missing ctmle-derivative incremental-interventions projection-compositions ctmle-oat-per-arm-parametric ctmle-oat-per-arm-parametric-extensions".split():
    s=next(x for x in g.registered() if x.slug==slug); m=importlib.import_module(s.runner_module)
    for mm in list(sys.modules.values()):
        if getattr(mm,"__name__","").startswith("cleverly") and getattr(mm,"classify",None) is o: mm.classify=w2
    kw={k:v for k,v in dict(replicates=1,n=s.n,n_jobs=1).items() if k in inspect.signature(m.draw_and_fit).parameters}
    m.draw_and_fit(**kw)
for r,(q,p,b) in SEEN.items(): print(r,"covariates",p,"by_arm",b,str(q).replace("\n"," ")[:600])
