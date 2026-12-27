"""walk containers of a sample of sweep kinds: writable arrays inside; recursion/err"""
import sys, warnings; warnings.simplefilter("ignore"); sys.path.insert(0,sys.argv[1])
import numpy as np, collections
import tests.unit._capability_sweep_support as S
from scipy import sparse
found=collections.defaultdict(list); n=0
def walk(x,p,seen,out,d=0):
    if id(x) in seen or d>7: return
    seen.add(id(x))
    if isinstance(x,np.ndarray):
        if x.flags.writeable and x.size: out.append(p)
        return
    if sparse.issparse(x): out.append(p+"<sparse>"); return
    if isinstance(x,dict) or type(x).__name__=="mappingproxy": [walk(v,f"{p}[{str(k)[:12]}]",seen,out,d+1) for k,v in x.items()]
    elif isinstance(x,(list,tuple)): [walk(v,p+"[]",seen,out,d+1) for v in x]
    elif hasattr(x,"__dict__") and not isinstance(x,type) and type(x).__module__.startswith("cleverly"): [walk(v,p+"."+k,seen,out,d+1) for k,v in vars(x).items()]
import time; t0=time.time()
for k in list(S.KINDS)[::2]:
    if time.time()-t0>400: break
    try: r=S.KINDS[k].fit()
    except Exception as e: continue
    d=getattr(r,"data",None)
    if d is None: continue
    out=[]; walk(d,type(d).__name__,set(),out); n+=1
    for o in set(out): found[o].append(k)
print(n,"kinds")
for o,ks in found.items(): print(o,len(ks),ks[:4])
