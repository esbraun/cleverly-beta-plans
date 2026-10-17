import json, glob, sys, numpy as np, collections
d = sys.argv[1]
acc = collections.defaultdict(lambda: collections.defaultdict(list))
for f in glob.glob(d + "/*.json"):
    for alias, r in json.load(open(f)).items():
        for k in ("wald", "bca", "boot_t", "sym_t"):
            lo, hi = r[k]; acc[alias][k].append(lo <= r["truth"] <= hi)
            acc[alias][k + "_w"].append((hi - lo) / (2 * r["se"]))
n = len(glob.glob(d + "/*.json")); print("replicates", n)
for a, v in acc.items():
    print(f"{a:30s} " + "  ".join(f"{k} {np.mean(v[k]):.4f}/{np.mean(v[k+'_w']):.2f}" for k in ("wald", "bca", "boot_t", "sym_t")))
