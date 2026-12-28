"""Print every estimate and standard error of every KIND as hex, to compare two trees."""
import os,hashlib,sys,warnings; warnings.simplefilter("ignore"); sys.path.insert(0,os.environ["TREE"])
import numpy as np
from tests.unit import _capability_sweep_support as S
k,n=map(int,sys.argv[1:3])
for name in list(S.KINDS)[k::n]:
    r=S.KINDS[name].fit(); e=getattr(r,"estimates",None)
    if e is None: print(name,"-"); continue
    for q,v in e.items():
        out=[]
        for a in ("psi","variance","std_error"):
            try: x=getattr(v,a); out.append(float(x).hex() if np.ndim(x)==0 else np.asarray(x,float).tobytes().hex())
            except Exception as err: out.append(type(err).__name__)
        c=getattr(v,"influence_curve",None)
        print(name,q,out,None if c is None else hashlib.md5(np.ascontiguousarray(c).tobytes()).hexdigest())
