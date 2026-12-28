"""census5.py SLUG REPS OUT BUDGET: replay a registered study with the library's own rule."""
"""census.py SLUG REPS OUT [BUDGET_S]: replay the first REPS keys of every cell of a study's loops, in process,
and record each plan estimate's clipped share, today's status and the ratio R (NaN on a hazard fit)."""
import os,sys,time,json,warnings,importlib,traceback
for v in ("OMP","OPENBLAS","MKL"): os.environ[v+"_NUM_THREADS"]="1"
os.environ["CLEVERLY_NUM_THREADS"]="1"
import numpy as np,pandas as pd
warnings.simplefilter("ignore")
slug,reps,out=sys.argv[1],int(sys.argv[2]),sys.argv[3]; budget=float(sys.argv[4]) if len(sys.argv)>4 else 1e9
meta={m["slug"]:m for m in json.load(open("/tmp/studies.json"))}[slug]
import cleverly.longitudinal.estimator as E
from cleverly.inference.influence import influence_variance
from tests.studies.evidence import replication as RP
KEY=["","", -1]; REC=[]; INFO=dict(slug=slug,loops=[],calls=0,off=0,errors=[],trunc=[]); T0=time.time()
STATUS=E.TRUNCATED_CUMULATIVE_STATUS


orig=E._estimates
def patched(data,fits,scaler,reference,**kw):
    r=orig(data,fits,scaler,reference,**kw); INFO["calls"]+=1; mode=kw.get("truncation","off")
    if mode=="off": INFO["off"]+=1; return r
    sh={}; 
    for f in fits.values():
        s=0.
        for nd in f.scored_nodes:
            q=E._clipped_prefix(f.cumulative_unbounded,f.cumulative,nd.time,nd.trained_on)
            if q.size: s=max(s,float(np.mean(q)))
        sh[id(f)]=s
    ad={id(f):mode=="auto" and E._admits_small(f) for f in fits.values()}; lev={}
    for name,e in r.estimates.items():
        fs=r.contributors[name]; s=max(sh[id(f)] for f in fs)
        t2=any(ad[id(f)] for f in fs) and bool(E.influence_row(name,np.asarray(e.influence_curve,float),cluster=data.cluster).variance_rel_sd>E.SPARSE_INFLUENCE_THRESHOLD)
        o=s>.05 or t2 or any(lev.get(id(f),False) for f in fs if len(fs)==2)
        if len(fs)==1: lev[id(fs[0])]=o
        REC.append((KEY[0],KEY[1],KEY[2],name,mode,s,e.bound_ratio,e.omission_reach,o,t2,str(e.inference),"H" if fs[0].hazard_clever is not None else "I",data.n))
    return r
E._estimates=patched
def fit_replicates(keys,fit_one,*,label,cell_of,replicate_of,draw=None,scenarios_of=None,collector=None,on_failure=None,**kw):
    groups={}; TL=time.time()
    for i,k in enumerate(keys):
        if not any(z in str(cell_of(k)) for z in ("support_loss","learned_mechanism")): continue
        g=(str(cell_of(k)),str(scenarios_of(k)) if scenarios_of else "")
        L=groups.setdefault(g,[])
        if len(L)<reps: L.append((i,k))
    fitted=[];kept=[]; done={}
    # round-robin, so a budget cuts replicates and not cells
    for j in range(reps):
        for g,L in groups.items():
            if j>=len(L): continue
            if time.time()-TL>budget: INFO["trunc"].append([label,j,len(groups)]); break
            i,k=L[j]; KEY[:]=[label,(g[0]+"|"+g[1])[:300],int(replicate_of(k))]
            try:
                v=fit_one(k,None if draw is None else draw(k))
                kept.append((i,k,v))
            except Exception as x: INFO["errors"].append([label,g[0][:80],repr(x)[:200]])
        else: continue
        break
    kept.sort(key=lambda z:z[0]); INFO["loops"].append([label,len(groups),len(kept),round(time.time()-T0,1)]); dump()
    if collector is not None:
        for p,(i,k,v) in enumerate(kept): collector.add(i,v)
    return RP.Outcomes(keys=[k for _,k,_ in kept],fitted=[v for *_,v in kept],failed=[],failures=pd.DataFrame(columns=list(RP.FAILURE_FIELDS)),reused=0,substituted=False)
def dump():
    pd.DataFrame(REC,columns="label cell rep name mode share R reach old t2 status eng n".split()).to_parquet(f"{out}/{slug}.parquet")
    INFO["sec"]=round(time.time()-T0,1); json.dump(INFO,open(f"{out}/{slug}.json","w"))
old=RP.fit_replicates; RP.fit_replicates=fit_replicates
run=importlib.import_module(meta["run"]); prop=importlib.import_module(meta["prop"])
for m in list(sys.modules.values()):
    if getattr(m,"fit_replicates",None) is old: m.fit_replicates=fit_replicates
    if getattr(m,"_estimates",None) is orig: m._estimates=patched
rec=run.STUDY
def go(f,what):
    try: f()
    except BaseException as x: INFO["errors"].append(["after:"+what,"",(repr(x)+" @ "+traceback.format_exc().strip().splitlines()[-3].strip())[:400]])
    dump()
KEY[0]="noseam"

KEY[:]=["noseam","",-1]
go(lambda:(prop.generate_property_artifacts if hasattr(prop,"generate_property_artifacts") else prop.generate_property_rows)(n_jobs=1),"properties")
INFO["done"]=True; dump()
