"""X156 p01: Monte Carlo smoke of the default (classifier) route and the density route.

Law in _law.py (both nuisances correctly specified by logistic regression on the classifier
route). Policies: Shift(0.5, cap=None), Shift(0.5, cap=1.5), Scale(1.2, cap=2.0). Alarm rule
(plan C2): coverage < 0.90 at nominal 0.95, or |bias| > 4 MC SE and > 0.1 outcome SD.

Run: python -I p01_smoke_coverage.py <route: classifier|density> <reps> <n>
"""

import sys, os, time, warnings
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
warnings.simplefilter("ignore")
import numpy as np
import _law as L
from cleverly import CausalStudy, ModifiedTreatmentPolicy
from cleverly.interventions import Scale, Shift

route, reps, n = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
pols = (Shift(0.5, cap=None), Shift(0.5, cap=1.5, name="+0.5 cap1.5"), Scale(1.2, cap=2.0, name="x1.2"))
truths = [L.truth(0.5), L.truth(0.5, cap=1.5), L.truth(None, cap=2.0, scale=1.2)]
extra = {} if route == "classifier" else {"ratio": "density"}
rows = []
t0 = time.time()
for r in range(reps):
    f = L.draw(n, 1000 + r)
    res = CausalStudy(f, design=L.design()).estimate(ModifiedTreatmentPolicy(pols), **L.learners(), random_state=r, **extra)
    fr = res.to_frame()
    rows.append(fr[["psi", "std_err"]].to_numpy())
    if r == 0:
        print(fr[["estimand", "psi", "std_err", "support"]].to_string())
        print("route line:", [l for l in str(res.summary()).splitlines() if "ratio" in l.lower()][:3])
arr = np.array(rows)
sd_y = float(L.draw(200000, 7).Y.std())
print(f"route={route} n={n} reps={reps} wall={time.time()-t0:.0f}s")
for k, t in enumerate(truths):
    psi, se = arr[:, k, 0], arr[:, k, 1]
    cov = np.mean(np.abs(psi - t) <= 1.96 * se)
    bias = psi.mean() - t
    mcse = psi.std(ddof=1) / np.sqrt(len(psi))
    alarm = cov < 0.90 or (abs(bias) > 4 * mcse and abs(bias) > 0.1 * sd_y)
    print(f"{pols[k].name if hasattr(pols[k],'name') else k}: truth={t:.4f} mean={psi.mean():.4f} bias={bias:+.4f} "
          f"mcse={mcse:.4f} sd={psi.std(ddof=1):.4f} mean_se={se.mean():.4f} se/sd={se.mean()/psi.std(ddof=1):.2f} "
          f"cov={cov:.3f} {'ALARM' if alarm else 'ok'}")
