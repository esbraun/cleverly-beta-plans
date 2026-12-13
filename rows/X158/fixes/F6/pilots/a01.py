"""Coverage of each candidate in p01 output, per cell and pair (binomial MCSE)."""
import glob, json, sys
from collections import defaultdict
import numpy as np
d = defaultdict(lambda: defaultdict(list))
for f in sorted(glob.glob(sys.argv[1] + "/*.jsonl")):
    for l in open(f):
        r = json.loads(l)
        for x in r["rows"]:
            d[r["cell"]][(x["h"], x["a0"])].append(x)
for cell, pairs in d.items():
    print(cell)
    for k, xs in pairs.items():
        R = len(xs); line = f"  {k} R={R}"
        for m in ("tmle", "os", "wtmle"):
            c = np.mean([abs(x[m] - x["T"]) <= 1.959964 * x[m + "_se"] for x in xs])
            b = np.mean([x[m] - x["T"] for x in xs]); sd = np.std([x[m] for x in xs])
            se = np.mean([x[m + "_se"] for x in xs])
            line += f" | {m} {c:.3f}({np.sqrt(c*(1-c)/R):.3f}) bias {b:+.4f} sd/se {sd/se:.2f}"
        print(line)
