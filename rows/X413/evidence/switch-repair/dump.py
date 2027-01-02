import os,sys,json,warnings,traceback
os.environ["OMP_NUM_THREADS"]="1"; sys.path[:0]=["src","."]
from tests.unit._capability_sweep_support import KINDS
i,k=map(int,sys.argv[1:]); out=open(f"out/d{i}.jsonl","w")
for j,(name,kind) in enumerate(KINDS.items()):
    if j%k!=i: continue
    rec={"kind":name}
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        try: r=kind.fit()
        except Exception as e:
            rec["refused"]=str(e)[:200]; out.write(json.dumps(rec)+"\n"); continue
    rec["warn"]=[(type(x.message).__name__,str(x.message)) for x in w if "cleverly" in type(x.message).__module__]
    est=getattr(r,"estimates",None) or {}
    rec["est"]={q:dict(shown=bool(e.supplies_inference),raw=e.inference,c=[(c.code,c.count,c.line,c.where,c.share) for c in e.cautions],a=list(e.assumptions),boot=[(c.code,c.count,c.line,c.where,c.share) for c in getattr(getattr(e,"bootstrap",None),"cautions",())],repr=repr(e)) for q,e in est.items()}
    warnings.simplefilter("ignore")
    for lab,f in dict(summary=lambda:str(r.summary()),repr=lambda:repr(r),assess=lambda:str(r.assess()),cols=lambda:list(r.to_frame().columns),
        adetail=lambda:[f"{getattr(x,'name','')}: {x.verdict} | {x.detail}" for x in r.assess().items]).items():
        try: rec[lab]=f()
        except Exception as e: rec[lab]="ERR "+type(e).__name__+": "+str(e)[:300]
    out.write(json.dumps(rec,default=str)+"\n"); out.flush()
