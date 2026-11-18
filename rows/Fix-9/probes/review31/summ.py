import json, sys, collections
import numpy as np
d = collections.defaultdict(list)
for f in sys.argv[1:]:
    for l in open(f):
        r = json.loads(l); d[(r["law"], r["n"], r["variant"])].append(r)
print("law n variant draws | ratio median | rem mean (sd) | z mean | cover | se_proxy mean | sec")
for k, v in sorted(d.items()):
    ra = np.array([r["ratio"] for r in v]); rem = np.array([r["rem"] for r in v]); z = np.array([r["z"] for r in v])
    print(k, len(v), "|", round(float(np.median(ra)), 4), "|", round(float(rem.mean()), 3), f"({rem.std(ddof=1) if len(v)>1 else 0:.3f})",
          "|", round(float(z.mean()), 3), "|", round(float(np.mean(np.abs(z) <= 1.96)), 3), "|",
          round(float(np.mean([r["se_ratio_proxy"] for r in v])), 3), "|", round(float(np.mean([r["sec"] for r in v])), 1))
