"""Which sensitivity readings move if 'the estimate reads supported' becomes 'the estimate carries no caution'.
python bits.py SHARD SHARDS  (library root, src on the path). One line per fit and estimate whose study row covers it."""
import os,sys,json,warnings
for v in("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ[v]="1"
sys.path[:0]=["src","."]; warnings.simplefilter("ignore")
from unittest.mock import patch
from types import SimpleNamespace as NS
from tests.unit._capability_sweep_support import KINDS
from cleverly.sensitivity import missingness as M, omitted_variable as O
from cleverly.validation import _interpretation as I
i,k=int(sys.argv[1]),int(sys.argv[2])
def clean(e): return not [c for c in e.cautions]
for j,(name,kind) in enumerate(KINDS.items()):
    if j%k!=i: continue
    try: r=kind.fit()
    except Exception as x: print(json.dumps(["refused",name,type(x).__name__,"support record" in str(x)]),flush=True); continue
    try: targets=M._tilt_targets(r) if M.fit_wide_tilt_refusal(r) is None else {}
    except Exception: targets={}
    est=getattr(r,"estimates",None) or {}
    for n,e in est.items():
        row=["est",name,n,e.support.label,sorted({c.code for c in e.cautions}),e.inference]
        if n in targets:
            try:
                ev=M._tilt_evidence(r,targets[n],directed=False); got=ev.reading(.5*.5+.01,.95); w=I.tilt_width(ev.support)
                with patch.object(I,"_reads_supported",lambda s:True): top=ev.reading(.26,.95)
                row+=["tilt",top.licensed,got.licensed,top.licensed and clean(e),w]
            except Exception as x: row+=["tilt-error",repr(x)[:80]]
        try:
            if e.inference and hasattr(r,"config"):
                old=I.read_limits; seen=[]
                def spy(*a,**kw):
                    x=old(*a,**kw); y=old(*a,**{**kw,"supported":True}); seen.append((y.licensed,x.licensed,y.licensed and clean(e),kw["width"])); return x
                with patch.object(I,"read_limits",spy): 
                    for est_ in ("plugin","riesz"):
                        O._limit_reading(r,n,(),est_,0.05,.95)
                row+=["ovb",seen]
        except Exception as x: row+=["ovb-error",repr(x)[:80]]
        print(json.dumps(row,default=str),flush=True)
