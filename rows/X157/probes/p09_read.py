import json, sys
import numpy as np
lines = [json.loads(l) for l in open(sys.argv[1])]
pop = lines[0]["population_truth"]; rows = lines[1:]
print("errors", [r for r in rows if "error" in r][:2])
for split in ("in_sample", "folds5"):
    rs = [r for r in rows if r["split"] == split and "cells" in r]
    if not rs: continue
    ident = max(abs(r["cells"]["1"]["psi"] - r["mean_y"]) for r in rs)
    print(f"{split}: delta=1 max |psi - mean(Y)| = {ident:.2e}")
    for d, t in pop.items():
        c = [r["cells"][d] for r in rs]
        psi = np.array([x["psi"] for x in c]); se = np.array([x["se"] for x in c])
        cov = np.mean([x["lo"] <= t <= x["hi"] for x in c]); bias = psi.mean() - t; mcse = psi.std(ddof=1) / np.sqrt(len(c))
        alarm = cov < 0.90 or (abs(bias) > 4 * mcse and abs(bias) > 0.05)
        print(f"  delta={d}: R={len(c)} bias={bias:+.4f} ({bias/mcse:+.1f} MCSE) cov={cov:.3f} se/sd={se.mean()/psi.std(ddof=1):.3f} labels={sorted({x['label'] for x in c})} {'ALARM' if alarm else ''}")
