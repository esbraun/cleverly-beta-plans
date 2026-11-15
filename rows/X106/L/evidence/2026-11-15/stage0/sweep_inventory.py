"""Stage-0 inventory of what result.assessment_cache retains, for every capability-sweep kind.

Run from the cleverly-tmle checkout root (so ``tests`` imports):
    python <this dir>/sweep_inventory.py [--out sweep_inventory.json]
Writes one record per kind: n, seconds, and per entry (operation, type, exclusive bytes, the
largest element count of any array or tuple reachable from the entry).
"""
import dataclasses, json, os, sys, time, warnings

warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.getcwd())
import numpy as np  # noqa: E402
from deepsize import deep  # noqa: E402
from tests.unit._capability_sweep_support import KINDS, sweep_arguments  # noqa: E402


def largest(obj, seen):
    if id(obj) in seen:
        return 0
    seen.add(id(obj))
    if isinstance(obj, np.ndarray):
        return obj.size
    best = 0
    if isinstance(obj, dict):
        items = list(obj.values())
    elif isinstance(obj, (list, tuple)):
        best = len(obj)
        items = list(obj)
    else:
        items = list(getattr(obj, "__dict__", {}).values())
        for slot in getattr(type(obj), "__slots__", ()) or ():
            if hasattr(obj, slot):
                items.append(getattr(obj, slot))
    for item in items:
        if isinstance(item, (str, bytes, int, float, bool, type(None))):
            continue
        best = max(best, largest(item, seen))
    return best


out_path = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else os.path.join(HERE, "sweep_inventory.json")
out = {}
for name, kind in KINDS.items():
    start = time.time()
    try:
        result = kind.build()
        arguments = sweep_arguments(result)
        result.assess(include_refits=True, include_retargets=True, arguments=arguments, random_state=0)
    except Exception as error:  # recorded, not hidden
        out[name] = {"error": f"{type(error).__name__}: {error}"}
        print(name, "ERROR", error, flush=True)
        continue
    data = getattr(result, "data", None)
    n = getattr(data, "n", None) or getattr(data, "n_obs", None)
    memo = set()
    for field in dataclasses.fields(result):
        if field.name != "assessment_cache":
            try:
                deep(getattr(result, field.name), memo)
            except Exception:
                pass
    rows = []
    for key, value in result.assessment_cache.items():
        rows.append([key.split(":")[0], type(value).__name__, deep(value, memo), largest(value, set())])
    out[name] = {"n": n, "seconds": round(time.time() - start, 2), "entries": rows}
    scaling = sorted({(r[0], r[1]) for r in rows if n and r[3] >= n})
    print(name, n, out[name]["seconds"], "entries", len(rows), "n-scaling:", scaling, flush=True)
    with open(out_path, "w") as handle:
        json.dump(out, handle, indent=1, default=str)
