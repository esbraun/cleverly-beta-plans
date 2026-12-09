"""P05: C2 Monte Carlo smoke of adaptive TMLE on the registered study laws (alarm rule only).

Laws a1b (bias linear in W, Psi), h2 (heterogeneous effect, Psi_2), a4 (controls-only external),
at n = 2,000 with the study's spline learners, 40 replicates each. Alarm: coverage below 0.90, or
|bias| above 4 MC SE and above 0.1 outcome SD. An alarm is not a finding (plan C2).

    cd cleverly-tmle && OPENBLAS_NUM_THREADS=1 python <this file> [reps]
"""
import sys, time
import numpy as np
sys.path.insert(0, ".")
from tests.studies._atmle_laws import LAWS, draw, exact_targets, fit_trial

reps = int(sys.argv[1]) if len(sys.argv) > 1 else 40
for name, pop in (("a1b", "pooled"), ("h2", "trial"), ("a4", "pooled")):
    law = LAWS[name]
    truth = exact_targets(law)["psi" if pop == "pooled" else "psi_2"]
    est, cov, t0 = [], [], time.time()
    for r in range(reps):
        res = fit_trial(draw(law, 2000, 1000 + r), law, population=pop, seed=r)
        e = res.estimate; lo, hi = e.ci
        est.append(e.psi); cov.append(lo <= truth <= hi)
    est = np.array(est); bias = est.mean() - truth; mcse = est.std(ddof=1) / np.sqrt(reps)
    alarm = np.mean(cov) < 0.90 or (abs(bias) > 4 * mcse and abs(bias) > 0.1 * law.sd_y)
    print(f"{name} {pop}: truth {truth:.4f} mean {est.mean():.4f} bias {bias:+.4f} (MC SE {mcse:.4f}) "
          f"coverage {np.mean(cov):.3f} [{reps} reps, {time.time()-t0:.0f}s] alarm={alarm}", flush=True)
