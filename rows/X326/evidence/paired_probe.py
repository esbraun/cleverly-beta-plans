"""Paired probe: refit committed draws under the repaired limits; one row per read."""
import os, sys, time, warnings
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ[k]="1"
warnings.filterwarnings("ignore")
from multiprocessing import Pool
import pandas as pd
from tests.studies import _learned_rule_ovb_limits_law as law
from tests.studies import learned_rule_ovb_limits as lr, learned_rule_ovb_limits_properties as lrp
from tests.studies import ovb_limit_default_level as d, ovb_limit_default_level_properties as dp
SCALES={}
_er, _rp = law.end_reading, d.read_parameter
def er(scenario, result, parameter, *a, **k):
    SCALES[scenario, parameter.label] = result[parameter.name].interval_scale
    return _er(scenario, result, parameter, *a, **k)
def rp(cell, label, result, name, *a, **k):
    SCALES[cell, label] = result[name].interval_scale
    return _rp(cell, label, result, name, *a, **k)
lr.check_support = lrp.check_support = lambda *a, **k: None
law.end_reading = er; d.read_parameter = rp
LRP = {}
def lrp_keys():
    if not LRP:
        for key in lrp._payloads(lr.STUDY, None): LRP.setdefault((key[0][0], key[0][1]), []).append(key)
    return LRP
def one(job):
    phase, cell, i = job
    SCALES.clear(); t=time.time()
    if phase=="lr-primary": key=(cell,i,law.N); rows=lr._primary(lr.STUDY,key,lr._sample(lr.STUDY,key))
    elif phase=="d-primary": key=(cell,i,d.PRIMARY_N); rows=d._primary(key,d._sample(key))
    elif phase=="d-prop": key=(cell,i,dp.PROPERTY_REPLICATES[cell]); rows=dp._replicate(key,dp._draw(key))
    else: key=lrp_keys()[cell][i]; rows=lrp._replication(key,lrp._draw(key))
    for r in rows:
        r["phase"]=phase; name=r.get("estimand") or r["cell"]; c=r.get("scenario") or name.split("_")[0]
        rest=name if "estimand" in r else name[len(c)+1:]
        labs=[l for (cc,l),s in SCALES.items() if cc==c and rest.startswith(l+"_") and s=="range_logit"]
        exact=[l for (cc,l) in SCALES if cc==c and rest.startswith(l+"_")]
        r["mean"]=int(bool(labs) and max(exact,key=len) in labs); r["seconds"]=time.time()-t
    return rows
def guarded(job):
    try: return job, one(job), ""
    except Exception as e: return job, [], repr(e)[:300]
def cells(phase):
    if phase=="lr-primary": return list(lr.STUDY.scenarios)
    if phase=="d-primary": return list(d.STUDY.scenarios)
    if phase=="d-prop": return list(dp.PROPERTY_REPLICATES)
    return list(lrp_keys())
if __name__=="__main__":
    phase,start,stop,jobs,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]
    only=set(sys.argv[6].split(",")) if len(sys.argv)>6 else None
    work=[(phase,c,i) for i in range(start,stop) for c in cells(phase) if only is None or (c if isinstance(c,str) else c[1]) in only]
    lrp_keys() if phase=="lr-prop" else None
    rows=[];errs=[]
    with Pool(jobs) as p:
        for job,r,e in p.imap_unordered(guarded,work,chunksize=4):
            rows+=r
            if e: errs.append((job,e))
    pd.DataFrame(rows).to_parquet(out); print(phase,len(work),"errors",len(errs),errs[:3])
