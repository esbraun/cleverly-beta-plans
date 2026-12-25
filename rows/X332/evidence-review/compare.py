"""List the fits that ran in the first output and fail in the second."""
import sys, collections
b, h = (dict(l.rstrip().split(" | ", 1) for l in open(p) if " | " in l) for p in sys.argv[1:3])
c = collections.Counter(); g = collections.defaultdict(list)
for k in h:
    if k in b:
        c[b[k][:2], h[k][:2], "fallback" in h[k]] += 1
        if b[k].startswith("ok") and h[k].startswith("FAIL"): g[k.split(" n=")[0].split(" c=")[0], h[k]].append(k.split(" ", 1)[1])
for k, v in g.items(): print(len(v), k, v[:6])
print(c)
