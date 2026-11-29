"""The TMLE estimate with the untargeted (one-step) IC's SE: SE ratio and coverage.

PYTHONPATH=<repo> python hybrid.py FILE [MAXDRAWS]
"""
import sys, json
import numpy as np
from tests.studies import mediation_static as study
recs = sorted((json.loads(l) for l in open(sys.argv[1]) if l.strip()), key=lambda r: r["replicate"])
if len(sys.argv) > 2: recs = recs[: int(sys.argv[2])]
name, n = recs[0]["law"], recs[0]["n"]; tr = study.truths(name)
print(f"{name} n={n} draws={len(recs)}: TMLE estimate with the one-step IC's SE")
for arm in recs[0]["arms"]:
    for lab in ("theta10", "ide", "iie"):
        a = np.array([r["arms"][arm][lab] for r in recs])
        e, s = a[:, 0], a[:, 4]
        print(f"  {arm:6s} {lab:8s} ratio {s.mean()/e.std(ddof=1):.3f} cov {np.mean(np.abs(e-tr[lab]) <= 1.96*s):.3f}"
              f"   (TMLE SE: ratio {a[:,1].mean()/e.std(ddof=1):.3f} cov {np.mean(np.abs(e-tr[lab]) <= 1.96*a[:,1]):.3f})")
