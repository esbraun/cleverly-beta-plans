import sys
import numpy as np
def deep(obj, memo):
    if id(obj) in memo: return 0
    memo.add(id(obj))
    if isinstance(obj, np.ndarray):
        return obj.nbytes + (deep(obj.base, memo) if isinstance(obj.base, np.ndarray) else 0)
    s = sys.getsizeof(obj)
    if isinstance(obj, (str, bytes, int, float, bool, type(None))): return s
    if isinstance(obj, dict):
        return s + sum(deep(k, memo) + deep(v, memo) for k, v in obj.items())
    if isinstance(obj, (tuple, list, set, frozenset)):
        return s + sum(deep(v, memo) for v in obj)
    mod = type(obj).__module__
    if mod.startswith("pandas"):
        try: return int(obj.memory_usage(deep=True).sum())
        except Exception: return int(obj.memory_usage(deep=True))
    if mod.startswith("polars"): return obj.estimated_size()
    if mod.startswith(("sklearn",)): return s
    d = getattr(obj, "__dict__", None)
    if d is not None: s += deep(d, memo)
    for slot in getattr(type(obj), "__slots__", ()) or ():
        if hasattr(obj, slot): s += deep(getattr(obj, slot), memo)
    return s

