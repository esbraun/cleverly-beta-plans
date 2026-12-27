"""Summary of the JSON lines of band_sim.py: band_summary.py file ..."""
import json, sys
import numpy as np
for f in sys.argv[1:]:
    R = [json.loads(x) for x in open(f)]
    for lab, S in (("all", R), ("a draw at the limit", [x for x in R if x["empty"] > 0]), ("over 5% of draws at the limit", [x for x in R if x["empty"] > .05])):
        if not S: continue
        n = len(S); dev = np.array([x["dev"] for x in S]); out = []
        for k in ("plan", "inf", "member"):
            c = np.array([x[k] for x in S], float); ok = np.isfinite(c)
            out.append(f"{k}: shown {ok.sum()}/{n} median c {np.median(c[ok]) if ok.any() else 0:.2f} max {c[ok].max() if ok.any() else 0:.0f} joint {np.mean(dev.max(1)[ok] <= c[ok]) if ok.any() else 0:.3f} without the rule {np.mean(dev[:, 1:].max(1)[ok] <= c[ok]) if ok.any() else 0:.3f}")
        print(f.split("/")[-1], lab, "| draws at the limit %.3f" % np.mean([x["empty"] for x in S]), "| multiplier c %.2f joint %.3f" % (np.median([x["mult"] for x in S]), np.mean([m.max() <= x["mult"] for m, x in zip(dev, S)])), *out, sep="\n    ")
