import glob, json, sys
from collections import defaultdict
import numpy as np
d = defaultdict(lambda: defaultdict(list))
for f in sorted(glob.glob("/tmp/claude-0/review-f6/out-*.jsonl")):
    for l in open(f):
        r = json.loads(l)
        for x in r["rows"]:
            d[r["cell"]][(x["h"], x["a0"])].append(x)
z=1.959964
combos=[("tmle","se_tmle"),("os","se_os"),("w","se_wQs"),("w","se_os"),("w","se_wlev"),("w","se_wnode"),("os","se_osnode")]
print("cols:", " ".join(f"{a}@{b}" for a,b in combos))
for cell, pairs in d.items():
    print(cell)
    for k, xs in pairs.items():
        R=len(xs); T=np.array([x["T"] for x in xs]); g=lambda m: np.array([x[m] for x in xs])
        s=f"  {k} R={R} kish~{np.median(g('kish')):.0f} |"
        for a,b in combos:
            c=np.mean(np.abs(g(a)-T)<=z*g(b)); s+=f" {c:.3f}"
        s+=f" | sd(os)/mean se: os {g('os').std()/g('se_os').mean():.2f} osnode {g('os').std()/g('se_osnode').mean():.2f} wnode {g('w').std()/g('se_wnode').mean():.2f}"
        print(s)
