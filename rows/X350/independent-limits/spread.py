"""Main against itself: spread.py a.jsonl b.jsonl. The gap of a fit is its largest move of a reported estimate or standard error, in standard errors."""
import json, sys, collections
import numpy as np
g = collections.defaultdict(list); moved = 0
for a, b in zip(*([json.loads(x) for x in open(p)] for p in sys.argv[1:3]), strict=True):
    for t in ("causes", "any"):
        if not isinstance(a[t], dict): continue
        gap = max(abs(a[t][k][j] - b[t][k][j]) / (a[t][k][1] or 1) for k in a[t] if "regimen[" in k for j in (0, 1))
        s = any(a[t][k][2:] != b[t][k][2:] for k in a[t] if "regimen[" in k); moved += s
        g[t, "converged" if a[t + " converged"] else "NOT converged", "full" if a["full"] else "not full", "weights" if a["wt"] else "no weights"].append(gap)
for k, v in sorted(g.items()): v = np.array(v); print(f"{', '.join(k):50s} fits {v.size:4d}  over 1e-9: {np.sum(v > 1e-9):4d}  over 1e-6: {np.sum(v > 1e-6):4d}  largest {v.max():.2g}")
print("fits with a moved status or label:", moved)
