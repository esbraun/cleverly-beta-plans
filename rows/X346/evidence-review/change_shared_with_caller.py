"""Does any container array of any KIND share memory with a frame or array handed to a public entry?"""
import os, sys, warnings, inspect, functools; warnings.simplefilter("ignore")
import numpy as np, narwhals as nw
sys.path.insert(0,os.environ["TREE"])
from tests.unit import _capability_sweep_support as S, _container_arrays_support as C
from cleverly.utils.frames import is_dataframe
import cleverly.study as st
seen=[]
def note(v,d=0):
    if isinstance(v,np.ndarray): seen.append(v)
    elif is_dataframe(v):
        f=nw.from_native(v,eager_only=True)
        for n in f.columns:
            a=f[n].to_native()
            try: seen.append(np.asarray(a.to_numpy() if hasattr(a,"to_numpy") else a))
            except Exception as e: pass
    elif isinstance(v,(list,tuple)) and d<2: [note(i,d+1) for i in v]
    elif isinstance(v,dict) and d<2: [note(i,d+1) for i in v.values()]
def wrap(fn):
    @functools.wraps(fn)
    def w(*a,**k):
        fr=inspect.currentframe().f_back
        while fr and fr.f_globals.get("__name__","")=="functools": fr=fr.f_back
        if not fr.f_globals.get("__name__","").startswith("cleverly"): note(a[1:]); note(k)
        return fn(*a,**k)
    return w
import cleverly, pkgutil, importlib
for m in list(sys.modules.values()):
    if getattr(m,"__name__","").startswith("cleverly"):
        for cl in list(vars(m).values()):
            if isinstance(cl,type) and cl.__module__.startswith("cleverly") and not cl.__dict__.get("_w",0):
                for n in ("fit","fit_data","from_frame","from_arrays","from_design","from_long_panel","from_time_to_event","estimate"):
                    f=cl.__dict__.get(n)
                    try:
                        if isinstance(f,classmethod): setattr(cl,n,classmethod(wrap(f.__func__)))
                        elif callable(f): setattr(cl,n,wrap(f))
                    except Exception: pass
                try: cl._w=1
                except Exception: pass
i=st.CausalStudy.__init__; st.CausalStudy.__init__=wrap(i)
k,n=int(sys.argv[1]),int(sys.argv[2]); done=0; none=0
for name in list(S.KINDS)[k::n]:
    seen.clear(); kind=S.KINDS[name]
    b=next((getattr(kind,a) for a in ("fit","builder","make","function","_build","fresh") if hasattr(kind,a)),None)
    try: r=b()
    except Exception as e: print(name,"ERR",type(e).__name__,str(e)[:80]); continue
    done+=1; none+=not seen
    bad=[w+p for w,c in C.containers_of(r).items() for p,a in C.arrays_of(c).items() if a.dtype!=object and any(s.dtype!=object and np.shares_memory(a,s) for s in seen)]
    wr=C.writable_arrays(r)
    if bad or wr: print(name,"SHARED",bad[:4],"WRITABLE",wr[:3])
print("done",done,"no input seen",none)
