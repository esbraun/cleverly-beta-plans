import sys, gc, hashlib
import numpy as np
sys.path.insert(0,'/tmp/claude-0/j2')
exec(open('/tmp/claude-0/j2/tprof.py').read().split("eng, f, fk = go(n); gc.collect()")[0])
eng, f, fk = go(n); r = eng.fit(f, **fk)
def base(a):
    while isinstance(a, np.ndarray) and isinstance(a.base, np.ndarray): a = a.base
    return a
arrs = []
seen=set()
def walk(o, path, depth):
    if depth > 16 or id(o) in seen: return
    seen.add(id(o))
    if isinstance(o, np.ndarray):
        if o.nbytes >= 1000: arrs.append((path, o))
        return
    if isinstance(o, (str, bytes, int, float, bool, type(None))): return
    if isinstance(o, dict): it = [(str(k), v) for k, v in o.items()]
    elif isinstance(o, (list, tuple)): it = [(str(i), v) for i, v in enumerate(o)]
    else:
        it = []
        if hasattr(o, '__dataclass_fields__'):
            for k in o.__dataclass_fields__:
                try: it.append((k, getattr(o, k)))
                except Exception: pass
        elif hasattr(o, '__dict__'): it = list(vars(o).items())
    for k, v in it: walk(v, path + '.' + k, depth + 1)
walk(r, 'R', 0)
groups = {}
for p, a in arrs:
    h = hashlib.sha1(a.dtype.str.encode() + str(a.shape).encode() + np.ascontiguousarray(a).tobytes()).hexdigest()
    groups.setdefault(h, []).append((p, a))
waste = 0; rows = []
for h, g in groups.items():
    bases = {id(base(a)): a for p, a in g}
    if len(bases) > 1:
        w = sum(a.nbytes for a in list(bases.values())[1:]); waste += w
        rows.append((w, len(bases), g[0][0], g[1][0], g[0][1].flags.writeable))
rows.sort(key=lambda x: -x[0])
tot = sum(base(a).nbytes for a in {id(base(a)): a for p, a in arrs}.values())
print(f"unique bytes {tot/2**20:.1f} MiB, duplicate content bytes {waste/2**20:.1f} MiB")
import re
cat = {}
for w, k, p1, p2, wr in rows:
    key = re.sub(r'\[[^\]]*\]|@ t=\d+|\.\d+', '', p1)
    c = cat.setdefault(key, [0, 0, wr]); c[0] += w; c[1] += 1
for k, (w, c, wr) in sorted(cat.items(), key=lambda x: -x[1][0])[:25]: print(f"{w/2**20:8.1f} MiB  groups={c:3d} writeable={wr}  {k}")
