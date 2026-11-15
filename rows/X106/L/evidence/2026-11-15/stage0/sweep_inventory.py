import sys, time, json, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, "/home/user/cleverly-tmle")
import numpy as np
sys.path.insert(0, '<evidence dir>')
from deepsize import deep  # reuse
from tests.unit._capability_sweep_support import KINDS, sweep_arguments
import dataclasses
out = {}
for name, kind in KINDS.items():
    t = time.time()
    try:
        res = kind.build()
        args = sweep_arguments(res)
        res.assess(include_refits=True, include_retargets=True, arguments=args, random_state=0)
    except Exception as e:
        print(name, "ERR", type(e).__name__, str(e)[:80]); continue
    n = None
    data = getattr(res, "data", None)
    n = getattr(data, "n", None) or getattr(data, "n_obs", None)
    memo = set()
    for f in dataclasses.fields(res):
        if f.name != "assessment_cache":
            try: deep(getattr(res, f.name), memo)
            except Exception: pass
    rows = []
    for k, v in res.assessment_cache.items():
        # max ndarray length
        mx = [0]
        def walk(o, seen):
            if id(o) in seen: return
            seen.add(id(o))
            if isinstance(o, np.ndarray): mx[0] = max(mx[0], o.size); return
            if isinstance(o, dict): [walk(x, seen) for x in o.values()]; return
            if isinstance(o, (list, tuple)): [walk(x, seen) for x in o]; return
            d = getattr(o, "__dict__", None)
            if d: walk(d, seen)
        walk(v, set())
        rows.append((k.split(":")[0], type(v).__name__, deep(v, memo), mx[0]))
    out[name] = {"n": n, "secs": round(time.time()-t, 1), "rows": rows}
    big = [r for r in rows if r[3] and n and r[3] >= n]
    print(name, n, round(time.time()-t,1), "entries", len(rows), "n-scaling:", sorted({(r[0], r[1]) for r in big}), flush=True)
json.dump(out, open("sweep_inv.json", "w"), indent=1, default=str)
