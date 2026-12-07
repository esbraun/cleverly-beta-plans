"""Read p06 smoke output: bias in MC SE and coverage by cell, against the population truth."""
import json, sys
import numpy as np
lines = [json.loads(l) for l in open(sys.argv[1])]
pop = lines[0]["population_truth"]
rows = lines[1:]
errs = [r for r in rows if "error" in r]
print("errors:", len(errs), errs[:2])
for ov in sorted({r["overlap"] for r in rows}):
    for d in pop[str(ov)]:
        cells = [r["cells"][d] for r in rows if r["overlap"] == ov and "cells" in r]
        psi = np.array([c["psi"] for c in cells]); se = np.array([c["se"] for c in cells])
        t = pop[str(ov)][d]
        cov = np.mean([(c["lo"] <= t <= c["hi"]) for c in cells])
        bias = psi.mean() - t; mcse = psi.std(ddof=1) / np.sqrt(len(psi))
        sd_ratio = se.mean() / psi.std(ddof=1)
        alarm = cov < 0.90 or (abs(bias) > 4 * mcse and abs(bias) > 0.1 * 0.5)
        labels = sorted({c["label"] for c in cells})
        print(f"overlap={ov} delta={d:>6} R={len(cells)} bias={bias:+.4f} ({bias/mcse:+.1f} MCSE) cov={cov:.3f} se/sd={sd_ratio:.3f} labels={labels} {'ALARM' if alarm else ''}")
