import glob, json
from collections import defaultdict
import numpy as np
d = defaultdict(lambda: defaultdict(list))
for f in sorted(glob.glob("/tmp/claude-0/review-f6/out-*.jsonl")):
    for l in open(f):
        r = json.loads(l)
        for x in r["rows"]: d[r["cell"]][(x["h"], x["a0"])].append(x)
z=1.959964
for cell, pairs in d.items():
    print(cell)
    for k, xs in pairs.items():
        g=lambda m: np.array([x[m] for x in xs]); T=g("T")
        mx=np.maximum(g("se_wnode"),g("se_wQs")); mo=np.maximum(g("se_osnode"),g("se_os"))
        print(f"  {k} median width ratio wnode/os {np.median(g('se_wnode')/g('se_os')):.3f} | w@max {np.mean(np.abs(g('w')-T)<=z*mx):.3f} os@max {np.mean(np.abs(g('os')-T)<=z*mo):.3f} w@max(node,os) {np.mean(np.abs(g('w')-T)<=z*np.maximum(g('se_wnode'),g('se_os'))):.3f} | bias w {np.mean(g('w')-T):+.4f} os {np.mean(g('os')-T):+.4f}")
