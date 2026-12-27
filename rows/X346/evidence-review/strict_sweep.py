"""Raw numbers of the capability-sweep fits, with nothing missing passed over, and writable arrays in their data.

From the root of a checkout: PYTHONPATH=src:. python strict_sweep.py OUT.json [START STEP]
Compare two outputs: python strict_sweep.py --compare BASE.json CHANGED.json
"""
import collections.abc, hashlib, json, sys, time, warnings
warnings.simplefilter("ignore")
if sys.argv[1] == "--compare":
    a, b = (json.load(open(p)) for p in sys.argv[2:4])
    assert a.keys() == b.keys(), "the two runs hold different kinds"
    num = lambda r: {k: v for k, v in r.items() if k not in ("writable", "seconds")}
    differ = [k for k in a if num(a[k]) != num(b[k])]
    print(len(a), "kinds,", sum(len(r.get("estimates", {})) for r in a.values()), "estimates; differ:", differ)
    print("errors:", {k: r["error"] for k, r in b.items() if "error" in r}, "\nno estimate recorded:", [k for k, r in a.items() if not r.get("estimates") and "error" not in r])
    print("no variance:", sum(e[1] is None for r in a.values() for e in r.get("estimates", {}).values()), " zero variance:", sum(e[1] == "0x0.0p+0" for r in a.values() for e in r.get("estimates", {}).values()), " summary raised:", [k for k, r in a.items() if str(r.get("summary")).startswith("raised")])
    for name, run in (("base", a), ("changed", b)):
        where = collections.Counter(w for r in run.values() for w in r.get("writable", ()))
        print(name, "writable arrays in", sum(bool(r.get("writable")) for r in run.values()), "kinds:", dict(where.most_common(40)))
    sys.exit()
import numpy as np
import tests.unit._capability_sweep_support as S
def digest(b): return hashlib.sha256(b).hexdigest()[:20]
def raw(v): return None if v is None else np.asarray(v, dtype=float).tobytes().hex() if np.ndim(v) else float(v).hex()
def walk(x, path, seen, out):
    if id(x) in seen: return
    seen.add(id(x))
    if isinstance(x, np.ndarray):
        if x.flags.writeable and x.size: out.add(path)
    elif isinstance(x, collections.abc.Mapping): [walk(v, path + "[k]", seen, out) for v in x.values()]
    elif isinstance(x, (list, tuple, set, frozenset)): [walk(v, path + "[]", seen, out) for v in (tuple.__iter__(x) if isinstance(x, tuple) else x)]
    elif hasattr(x, "__dict__") and not isinstance(x, type) and type(x).__module__.startswith("cleverly"):
        [walk(v, f"{path}.{k}", seen, out) for k, v in vars(x).items()]
def found(r):
    e = getattr(r, "estimates", None)
    return dict(e.items()) if hasattr(e, "items") else {}
start, step = (int(v) for v in sys.argv[2:4]) if len(sys.argv) > 3 else (0, 1)
rows = {}
for kind in list(S.KINDS)[start::step]:
    t, row = time.time(), {}
    try:
        r = S.KINDS[kind].fit(); row["class"] = type(r).__name__
        row["estimates"] = {str(k): [raw(e.psi), raw(getattr(e, "variance", None)), str(getattr(e, "inference", None)), str(getattr(e, "support", None))[:300],
            None if getattr(e, "influence_curve", None) is None else digest(np.asarray(e.influence_curve, float).tobytes())] for k, e in found(r).items()}
        try: row["summary"] = digest(str(r.summary()).encode())
        except Exception as x: row["summary"] = f"raised {type(x).__name__}: {x}"[:200]
        out = set(); walk(getattr(r, "data", None), "data", set(), out); row["writable"] = sorted(out)
        if not row["estimates"]:
            row["fields"] = sorted((k, digest(np.asarray(v, float).tobytes())) for k, v in vars(r).items() if isinstance(v, (float, np.ndarray)) and np.asarray(v).dtype.kind in "fiu")
    except Exception as x: row["error"] = f"{type(x).__name__}: {x}"[:200]
    row["seconds"] = round(time.time() - t, 2); rows[kind] = row
    json.dump(rows, open(sys.argv[1], "w"))
