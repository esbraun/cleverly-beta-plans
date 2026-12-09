import sys, json, collections, numpy as np
rows = [json.loads(l) for l in open(sys.argv[1])]
by = collections.defaultdict(list)
for r in rows: by[r["case"]].append(r)
for k, v in by.items():
    ok = [r for r in v if "psi" in r]; t = ok[0]["truth"]; psi = np.array([r["psi"] for r in ok])
    cov = np.mean([r["lo"] <= t <= r["hi"] for r in ok]); bias = psi.mean()-t; mcse = psi.std(ddof=1)/np.sqrt(len(psi))
    se_ratio = np.mean([r["se"] for r in ok])/psi.std(ddof=1)
    alarm = cov < 0.90 or (abs(bias) > 4*mcse and abs(bias) > 0.1*0.5)
    print(f"{k:30s} R={len(ok)} err={len(v)-len(ok)} cov={cov:.3f} bias={bias:+.4f} ({bias/mcse:+.1f} MCSE) se/sd={se_ratio:.2f} {'ALARM' if alarm else 'ok'}")
