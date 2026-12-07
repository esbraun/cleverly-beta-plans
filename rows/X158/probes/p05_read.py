import json, sys, numpy as np, collections
recs = [json.loads(l) for l in open(sys.argv[1])]
errs = [r for r in recs if "error" in r]; ok = [r for r in recs if "rows" in r]
print(len(ok), "fits", len(errs), "errors", errs[:2])
by = collections.defaultdict(list); joint = []
for r in ok:
    joint.append(all(x["blo"] <= x["truth"] <= x["bhi"] for x in r["rows"]))
    for x in r["rows"]: by[x["name"]].append(x)
for k, xs in by.items():
    psi = np.array([x["psi"] for x in xs]); t = xs[0]["truth"]; se = np.array([x["se"] for x in xs])
    cov = np.mean([x["lo"] <= t <= x["hi"] for x in xs]); bias = psi.mean()-t; mcse = psi.std()/np.sqrt(len(psi))
    print(f"{k:32s} cov={cov:.3f} bias={bias:+.4f} ({bias/mcse:+.1f} MCSE) sd={psi.std():.4f} mean_se={se.mean():.4f} ratio={se.mean()/psi.std():.2f} sup={collections.Counter(x['support'] for x in xs).most_common(2)} kish={np.mean([x['kish'] for x in xs]):.0f}")
print("band joint coverage", np.mean(joint))
