"""After each sweep fit: every array/list/dict/set/learner of the caller's that the result still reaches."""
import sys, json, types, warnings, functools, collections, time, inspect, re
warnings.simplefilter("ignore"); sys.path.insert(0, sys.argv[3])
import numpy as np, pandas as pd
import tests.unit._capability_sweep_support as S
import cleverly, cleverly.estimators, cleverly.longitudinal, cleverly.survival, cleverly.interventions
arrs, conts = {}, {}
def isframe(o): return isinstance(o, (pd.DataFrame, pd.Series, pd.Index)) or type(o).__module__.startswith(("polars","pyarrow"))
def leafy(o): return o is None or isinstance(o, (str, bytes, int, float, bool, complex, np.generic, type, types.ModuleType)) or isframe(o)
def children(o):
    if isinstance(o, (dict, types.MappingProxyType)): return [(f"[{str(k)[:20]!r}]", v) for k, v in o.items()]
    if isinstance(o, (list, tuple, set, frozenset, collections.deque)): return [("[]", v) for v in o]
    if isinstance(o, types.FunctionType):
        out=[]
        for c in (o.__closure__ or ()):
            try: out.append(("<cl>", c.cell_contents))
            except ValueError: pass
        return out
    if isinstance(o, types.MethodType): return [("<self>", o.__self__)]
    if isinstance(o, functools.partial): return [("<partial>", (o.func, o.args, o.keywords))]
    out = [("."+k, v) for k, v in getattr(o, "__dict__", {}).items()] if hasattr(o, "__dict__") else []
    for c in type(o).__mro__:
        sl = c.__dict__.get("__slots__", ())
        for s in ([sl] if isinstance(sl, str) else sl):
            if s not in ("__dict__","__weakref__"):
                try: out.append(("."+s, getattr(o, s)))
                except AttributeError: pass
    return out
def walk(root):
    seen, stack = {}, [("", root)]
    while stack:
        p, o = stack.pop()
        if leafy(o) or id(o) in seen: continue
        seen[id(o)] = (p, o)
        if not isinstance(o, np.ndarray): stack.extend((p+n, v) for n, v in children(o))
    return seen
def record(root):
    frames=[]
    seen, stack = set(), [root]
    while stack:
        o = stack.pop()
        if isinstance(o, pd.DataFrame):
            for c in o.columns:
                v=o[c].to_numpy()
                if isinstance(v,np.ndarray) and v.size: arrs[id(v)]=(f"col {c}", v)
            continue
        if isinstance(o, pd.Series): v=o.to_numpy(); arrs[id(v)]=("series",v); continue
        if leafy(o) or id(o) in seen: continue
        seen.add(id(o))
        if isinstance(o, np.ndarray):
            if o.size: arrs[id(o)]=("arr",o)
            continue
        if isinstance(o,(dict,list,set)): conts[id(o)]=o
        stack.extend(v for _, v in children(o))
def outside():
    f=sys._getframe(2)
    while f.f_code.co_filename.endswith("share.py"): f=f.f_back
    return "/src/cleverly/" not in f.f_code.co_filename and "dataclasses" not in f.f_code.co_filename and "<string>" not in f.f_code.co_filename and "/tests/" in f.f_code.co_filename
def wrapf(orig, skipself):
    @functools.wraps(orig)
    def w(*a, **k):
        if outside(): record((a[1:] if skipself else a, k))
        return orig(*a, **k)
    return w
done=set()
for mod in [m for n,m in list(sys.modules.items()) if n.startswith("cleverly")]:
    for c in list(vars(mod).values()):
        if inspect.isclass(c) and c.__module__.startswith("cleverly") and c not in done:
            done.add(c)
            for n in list(c.__dict__):
                f=c.__dict__[n]
                try:
                    if n in ("__init__","fit","fit_data","estimate","identify","refit") or n.startswith("with_"):
                        if inspect.isfunction(f): setattr(c,n,wrapf(f,True))
                    elif n in ("from_frame","from_arrays","from_long") and isinstance(f,classmethod): setattr(c,n,classmethod(wrapf(f.__func__,True)))
                except TypeError: pass
kinds=list(S.KINDS); i,m=int(sys.argv[1]),int(sys.argv[2])
out=open(f"{sys.argv[4]}_{i}.jsonl","w")
pat=lambda p: re.sub(r"\[('|\")[^\]]*\]","[k]",p)
for kind in kinds[i::m]:
    arrs.clear(); conts.clear(); t=time.time()
    try:
        r=S.KINDS[kind].fit(); seen=walk(r); A=set(); C=set()
        for p,o in seen.values():
            if isinstance(o,np.ndarray):
                if not o.size: continue
                for tag,v in arrs.values():
                    if np.may_share_memory(o,v):
                        try: s=np.shares_memory(o,v,max_work=10000)
                        except Exception: s=True
                        if s: A.add(pat(p)+" <- "+tag)
            elif id(o) in conts: C.add(pat(p)+":"+type(o).__name__)
        rec=dict(kind=kind,result=type(r).__name__,na=len(arrs),nc=len(conts),arrays=sorted(A),containers=sorted(C),s=round(time.time()-t,1))
    except Exception as e: rec=dict(kind=kind,error=f"{type(e).__name__}: {e}"[:200])
    out.write(json.dumps(rec)+"\n"); out.flush()
