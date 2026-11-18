import json, sys, collections
import numpy as np
rows = [json.loads(l) for l in open(sys.argv[1]) if l.startswith("{")]
keys = sys.argv[2].split(",") if len(sys.argv) > 2 else None
g = collections.defaultdict(list)
for r in rows:
    g[(r["law"], r["n"])].append(r)
for (law, n), rs in sorted(g.items()):
    ks = keys or [k for k in rs[0] if "|" in k and not k.startswith("max_")]
    out = []
    for k in ks:
        v = np.array([r[k] for r in rs if k in r], float)
        if v.size:
            out.append(f"{k}={np.median(v):.4f}[{v.min():.3f},{v.max():.3f}]")
    print(law, n, len(rs), " ".join(out))
