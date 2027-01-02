"""Every shown estimate of the 253 kinds whose raw status is one of the eight: does it carry a caution or a note? python carry.py SHARD SHARDS"""
import os,sys,warnings
os.environ["OMP_NUM_THREADS"]="1"; sys.path[:0]=["src","."]; warnings.simplefilter("ignore")
from tests.unit._capability_sweep_support import KINDS
i,k=map(int,sys.argv[1:]); n=m=0
for j,(name,kind) in enumerate(KINDS.items()):
    if j%k!=i: continue
    try: r=kind.fit()
    except Exception: continue
    for q,e in (getattr(r,"estimates",None) or {}).items():
        if not e.supplies_inference: continue
        d=e.to_dict().get("inference","influence_curve")
        if d!="influence_curve": print("EXPORT",name,q,d)
        n+=1
        if e.inference!="influence_curve":
            m+=1
            if not e.cautions: print("NO CAUTION",name,q,e.inference,[t for t in e.assumptions if "checked" in t],flush=True)
print("shown",n,"with one of the eight",m)
