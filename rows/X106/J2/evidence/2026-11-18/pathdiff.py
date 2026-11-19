"""Per-path digests of a fit result, to locate where two arms differ. Usage: PYTHONPATH=ARM/src pathdiff.py CASE N OUT.json"""
import dataclasses, hashlib, json, os, sys, warnings
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "assessment"))
sys.setrecursionlimit(20000)
case, n, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
import probe_cases
warnings.simplefilter("ignore")
result = probe_cases.build(case, n)()
rows = {}
def walk(v, path, seen, depth=0):
    if depth > 12: return
    if isinstance(v, np.ndarray):
        b = np.ascontiguousarray(v).tobytes() if v.dtype != object else repr(v.tolist()).encode()
        rows[path] = f"{v.dtype}{v.shape}:" + hashlib.sha256(b).hexdigest()[:12]; return
    if isinstance(v, (int, float, str, bool, bytes, type(None), np.generic)):
        rows[path] = repr(v)[:60]; return
    if id(v) in seen: rows[path] = "<seen>"; return
    seen.add(id(v))
    if dataclasses.is_dataclass(v) and not isinstance(v, type):
        rows[path] = type(v).__name__
        for f in dataclasses.fields(v):
            if f.name == "provenance": continue
            try: x = getattr(v, f.name)
            except Exception as e: x = f"<{type(e).__name__}>"
            walk(x, f"{path}.{f.name}", seen, depth + 1)
    elif isinstance(v, dict):
        rows[path] = f"dict{len(v)}"
        for k in sorted(v, key=repr): walk(v[k], f"{path}[{k!r}]", seen, depth + 1)
    elif isinstance(v, (list, tuple)):
        rows[path] = f"{type(v).__name__}{len(v)}"
        for i, x in enumerate(v): walk(x, f"{path}[{i}]", seen, depth + 1)
    elif isinstance(v, (pd.DataFrame, pd.Series)):
        rows[path] = hashlib.sha256(pd.util.hash_pandas_object(v).values.tobytes()).hexdigest()[:12]
    elif not callable(v) and type(v).__module__.split(".")[0] in ("cleverly", "sklearn"):
        rows[path] = type(v).__name__
        state = dict(vars(v)) if hasattr(v, "__dict__") else {}
        for klass in type(v).__mro__:
            for name in getattr(klass, "__slots__", ()):
                if name not in ("__dict__", "__weakref__") and hasattr(v, name): state[name] = getattr(v, name)
        for k in sorted(state): walk(state[k], f"{path}.{k}", seen, depth + 1)
    else:
        rows[path] = type(v).__name__
walk(result, "r", set())
json.dump(rows, open(out, "w"))
