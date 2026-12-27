"""Which objects of a result are the caller's own?  One line per sweep kind.

Wraps every public estimator constructor and ModelSpec/TMLEMethod/LearnedRule constructor and records every
learner handed in. After the fit, walks the result and reports each recorded object that it still reaches.
"""
import sys, os, json, types, warnings, functools, collections, time
warnings.simplefilter("ignore")
sys.path.insert(0, sys.argv[3])
import numpy as np, pandas as pd
import tests.unit._capability_sweep_support as S

given, holders = {}, {}
def leafy(o):
    return o is None or isinstance(o, (str, bytes, int, float, bool, complex, np.ndarray, np.generic, type, types.ModuleType, pd.DataFrame, pd.Series, pd.Index))
def children(o):
    if isinstance(o, (dict, types.MappingProxyType)):
        return [(f"[{str(k)[:20]!r}]", v) for k, v in o.items()]
    if isinstance(o, (list, tuple, set, frozenset, collections.deque)):
        return [("[]", v) for v in o]
    if isinstance(o, types.FunctionType):
        out = []
        for c in (o.__closure__ or ()):
            try: out.append(("<closure>", c.cell_contents))
            except ValueError: pass
        return out
    if isinstance(o, types.MethodType): return [("<self>", o.__self__)]
    if isinstance(o, functools.partial): return [("<partial>", (o.func, o.args, o.keywords))]
    out = [("." + k, v) for k, v in getattr(o, "__dict__", {}).items()] if hasattr(o, "__dict__") else []
    for c in type(o).__mro__:
        for s in ([c.__dict__["__slots__"]] if isinstance(c.__dict__.get("__slots__"), str) else c.__dict__.get("__slots__", ())):
            if s not in ("__dict__", "__weakref__"):
                try: out.append(("." + s, getattr(o, s)))
                except AttributeError: pass
    return out
edges = {}
def walk(root):
    edges.clear()
    seen, stack = {}, [("", root)]
    while stack:
        path, o = stack.pop()
        if leafy(o): continue
        if id(o) in given and is_learner(o): edges.setdefault(id(o), set()).add(path)
        if id(o) in seen: continue
        seen[id(o)] = (path, o)
        stack.extend((path + n, v) for n, v in children(o))
    return seen
def is_learner(o): return not isinstance(o, type) and hasattr(o, "fit") and (hasattr(o, "get_params") or type(o).__name__ in ("CoxHazard", "StratifiedNelsonAalen"))

import inspect, cleverly
from cleverly import methods
from cleverly.estimators import *  # noqa
import cleverly.estimators, cleverly.longitudinal, cleverly.survival, cleverly.interventions, cleverly.riesz
done = set()
from cleverly import study as _study
_orig = _study.IdentifiedEffect.estimate
def _est(self, *a, **k):
    if "/src/cleverly/" not in sys._getframe(1).f_code.co_filename or True:
        for _, o in walk((a, k, self)).values():
            if is_learner(o): given[id(o)] = o
    return _orig(self, *a, **k)
_study.IdentifiedEffect.estimate = _est
depth = [0]
def wrap(cls):
    if cls in done or "__init__" not in cls.__dict__: return
    done.add(cls); orig = cls.__init__
    @functools.wraps(orig)
    def init(self, *a, **k):
        f = sys._getframe(1).f_code.co_filename
        if "/src/cleverly/" not in f:
            for _, o in walk((a, k)).values():
                if is_learner(o): given[id(o)] = o
        if "_capability_sweep_support" in f or "/tests/" in f: holders[id(self)] = self
        return orig(self, *a, **k)
    cls.__init__ = init
for mod in [m for n, m in list(sys.modules.items()) if n.startswith("cleverly")]:
    for c in list(vars(mod).values()):
        if inspect.isclass(c) and c.__module__.startswith("cleverly") and (hasattr(c, "fit") or c.__name__.endswith(("Method", "Spec", "Rule", "Regimen", "RuleLearner"))): wrap(c)

kinds = list(S.KINDS); i, m = int(sys.argv[1]), int(sys.argv[2])
out = open(f"./{sys.argv[4]}_{i}.jsonl", "w")
for kind in kinds[i::m]:
    given.clear(); holders.clear(); t = time.time()
    k = S.KINDS[kind]
    try:
        r = (getattr(k, "fit", None) or getattr(k, "build", None) or k[0])()
        seen = walk(r)
        import re
        pat = lambda p: re.sub(r"\['[^']*'\]", "[k]", p)
        L = sorted({pat(p) for j in given if j in edges for p in edges[j]})
        H = sorted({pat(seen[j][0]) + ":" + type(holders[j]).__name__ for j in holders if j in seen})
        rec = dict(kind=kind, result=type(r).__name__, given=len(given), learners=L, holders=H, s=round(time.time()-t, 1))
    except Exception as e:
        rec = dict(kind=kind, error=f"{type(e).__name__}: {e}"[:200])
    out.write(json.dumps(rec) + "\n"); out.flush()
