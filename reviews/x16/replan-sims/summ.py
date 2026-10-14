import json, sys
import numpy as np
from collections import Counter
d = json.load(open(sys.argv[1]))
t = d["truth"]
R = d["res"]
psi = np.array([r["psi"] for r in R])
sd = psi.std(ddof=1)
print(d["which"], "reps", len(R), "truth %.4f sd(psi) %.4f" % (t, sd))
for key in ["psi", "nofinal", "stuck0", "tmle_full", "plugin"]:
    v = np.array([r[key] for r in R])
    diff = v - psi
    print("%-10s bias/sd %+.3f  sd %.4f  shift_vs_psi mean/sd %+.3f  sd(diff)/sd %.3f" % (
        key, (v.mean() - t) / sd, v.std(ddof=1), diff.mean() / sd, diff.std(ddof=1) / sd))
print("selected", sorted(Counter(r["selected"] for r in R).items()))
print("final", sorted(Counter(str(r["final"]) for r in R).items()))
if "stuck0_final" in R[0]:
    print("stuck0_final", sorted(Counter(str(r["stuck0_final"]) for r in R).items()))
per = np.array([r["per"] for r in R])
print("per-candidate bias/sd", np.round((per.mean(0) - t) / sd, 2).tolist())
se = np.array([r["se"] for r in R])
cov = np.mean(np.abs(psi - t) <= 1.96 * se)
print("plugin se ratio %.3f coverage %.3f" % (se.mean() / sd, cov))
print("secs mean %.2f" % np.mean([r["secs"] for r in R]))
