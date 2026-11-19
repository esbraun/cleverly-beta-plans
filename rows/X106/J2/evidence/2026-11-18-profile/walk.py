import sys, gc
import numpy as np
sys.path.insert(0,'/tmp/claude-0/j2')
exec(open('/tmp/claude-0/j2/tprof.py').read().split("eng, f, fk = go(n); gc.collect()")[0])
eng, f, fk = go(n); r = eng.fit(f, **fk)
seen = {}; tot = {}; shared = {}
def base(a):
    while isinstance(a, np.ndarray) and a.base is not None and isinstance(a.base, np.ndarray): a = a.base
    return a
def walk(o, path, depth, vis):
    if depth > 14 or id(o) in vis: return
    vis.add(id(o))
    if isinstance(o, np.ndarray):
        b = base(o); key = '.'.join(p for p in path.split('.') if not p.startswith('#'))
        if id(b) in seen: shared[key] = shared.get(key, 0) + o.nbytes; return
        seen[id(b)] = b; tot[key] = tot.get(key, 0) + b.nbytes; return
    if isinstance(o, (str, bytes, int, float, bool, type(None))): return
    if isinstance(o, dict): it = [(str(k)[:12], v) for k, v in o.items()]
    elif isinstance(o, (list, tuple)): it = [('#', v) for v in o]
    else:
        it = []
        if hasattr(o, '__dataclass_fields__'):
            for k in o.__dataclass_fields__:
                try: it.append((k, getattr(o, k)))
                except Exception: pass
        elif hasattr(o, '__dict__'): it = list(vars(o).items())
    for k, v in it: walk(v, path + '.' + k, depth + 1, vis)
walk(r, 'R', 0, set())
agg = {}
for k, v in tot.items():
    kk = k.split('.')[-1] if not k.split('.')[-1] in ('values','observed','treatment','influence_curve') else '.'.join(k.split('.')[-2:]); agg[kk] = agg.get(kk, 0) + v
print('unique total MiB', sum(tot.values())/2**20)
for k, v in sorted(agg.items(), key=lambda x: -x[1])[:30]: print(f"{v/2**20:8.1f} {k}")
sagg = {}
for k, v in shared.items():
    kk = '.'.join(k.split('.')[-2:]); sagg[kk] = sagg.get(kk, 0) + v
print('already shared refs:', {k: round(v/2**20,1) for k,v in sorted(sagg.items(), key=lambda x:-x[1])[:12]})
