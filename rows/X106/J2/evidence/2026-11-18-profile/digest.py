"""Hash every array and scalar reachable from a fit's result, by path (content, not identity)."""
import sys, hashlib, gc, json
import numpy as np
sys.path.insert(0, '/tmp/claude-0/j2')
import cleverly
exec(open('/tmp/claude-0/j2/tprof.py').read().split("eng, f, fk = go(n); gc.collect()")[0].replace("T0=T; T=2; eng, f, fk = go(2000); eng.fit(f, **fk); T=T0",""))
eng, f, fk = go(n); r = eng.fit(f, **fk)
items = []
seen = set()
def walk(o, path, depth):
    if depth > 18: return
    if isinstance(o, np.ndarray):
        items.append((path, hashlib.sha1(o.dtype.str.encode() + str(o.shape).encode() + np.ascontiguousarray(o).tobytes()).hexdigest()[:16])); return
    if isinstance(o, (str, bytes, int, float, bool, type(None))):
        items.append((path, repr(o))); return
    if id(o) in seen: items.append((path, 'seen:' + type(o).__name__)); return
    seen.add(id(o))
    if isinstance(o, dict): it = [(repr(k), v) for k, v in o.items()]
    elif isinstance(o, (list, tuple)): it = [(str(i), v) for i, v in enumerate(o)]
    else:
        it = []
        if hasattr(o, '__dataclass_fields__'):
            for k in o.__dataclass_fields__:
                try: it.append((k, getattr(o, k)))
                except Exception as e: it.append((k, 'ERR'))
        elif hasattr(o, '__dict__') and type(o).__module__.startswith('cleverly'): it = list(vars(o).items())
        else: items.append((path, type(o).__name__)); return
    for k, v in it: walk(v, path + '.' + k, depth + 1)
walk(r, 'R', 0)
h = hashlib.sha1('\n'.join(f'{p}={v}' for p, v in items).encode()).hexdigest()
print(json.dumps(dict(file=cleverly.__file__, n_items=len(items), digest=h, summary=hashlib.sha1(str(r.summary()).encode()).hexdigest()[:16])))
with open(sys.argv[-1], 'w') as fh: fh.write('\n'.join(f'{p}={v}' for p, v in items))
