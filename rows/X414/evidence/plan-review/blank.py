"""Do numbers, intervals, statuses, cautions or refusals depend on the support records?  python blank.py MODE SHARD SHARDS OUT
MODE blank: every estimate gets one and the same empty record when it is built. Run from the library root, then compare the files."""
import os,sys,json,warnings
for v in("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ[v]="1"
sys.path[:0]=["src","."]; warnings.simplefilter("ignore")
from tests.unit._capability_sweep_support import KINDS
from cleverly.inference.influence import ParameterEstimate as P
from cleverly._support import Support
mode,i,k,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
if mode=="blank":
    old=P.__post_init__; one=Support("experimental","")
    def post(self):
        if self.support is not None: object.__setattr__(self,"support",one)
        old(self)
    P.__post_init__=post
def val(f):
    try: return repr(f())
    except Exception as x: return type(x).__name__+str(x)[:200]
with open(out,"w") as o:
    for j,(name,kind) in enumerate(KINDS.items()):
        if j%k!=i: continue
        with warnings.catch_warnings(record=True) as W:
            warnings.simplefilter("always")
            try: r=kind.fit()
            except Exception as x: print(json.dumps([name,{"refused":type(x).__name__+str(x)[:200]}]),file=o,flush=True); continue
        d={}
        for n,e in (getattr(r,"estimates",None) or {}).items():
            d[n]=[val(lambda:e.psi),val(lambda:e.variance),val(lambda:e.ci),val(lambda:e.pvalue),e.inference,val(lambda:e.reference_df),[(c.code,c.where,c.count) for c in getattr(e,"cautions",())],val(lambda:e.bootstrap and (e.bootstrap.ci,e.bootstrap.diagnostic,e.bootstrap.below_floor))]
        for b in("bands","simultaneous"): d["_"+b]=val(lambda:{q:v for q,v in getattr(getattr(r,b,None),"bands",{}).items()})
        d["_warnings"]=sorted(w.category.__name__ for w in W)
        print(json.dumps([name,d],default=str),file=o,flush=True)
