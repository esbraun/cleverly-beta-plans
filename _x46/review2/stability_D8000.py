"""X46 rev 2 review: repeat-stability power on law D at n = 8,000 (LTMLE, g_bounds 0.01).

One fixed sample; T trials; trial t draws three fold seeds from CrossFitPlan(random_state=t,
repeats=3).seeds(); single = draw 0, median = median of the three. Reports sd ratio and a
99% paired bootstrap interval. Usage: stability_D8000.py T
"""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[v] = "1"
os.environ["X46_G"] = "0.01"
import sys, warnings
import numpy as np
sys.path.insert(0, "/home/claude/cleverly-tmle")
sys.path.insert(0, "/home/claude/cleverly-beta-plans/_x46/rem")
import pilot
from cleverly.learners.crossfit import CrossFitPlan
from cleverly.longitudinal import LTMLE
from tests import discrete_law_longitudinal as dlaw
from tests.studies.ltmle_crossfit_properties import sample
warnings.simplefilter("ignore")
T = int(sys.argv[1])
frame = sample(dlaw.PROBS, 8000, 46_300_001)
names = ["ate_regimen[always vs never]", "ate_regimen[treat_if_l2 vs never]"]
single, med = {k: [] for k in names}, {k: [] for k in names}
for t in range(T):
    seeds = CrossFitPlan(n_folds=5, random_state=1000 + t, repeats=3).seeds()
    fits = [pilot.law_d(LTMLE, frame, s) for s in seeds]
    for k in names:
        p = np.array([f[k].psi for f in fits])
        single[k].append(p[0]); med[k].append(np.median(p))
rng = np.random.default_rng(0)
for k in names:
    s, m = np.array(single[k]), np.array(med[k])
    ratio = m.std(ddof=1) / s.std(ddof=1)
    boots = []
    for _ in range(4000):
        i = rng.integers(0, T, T)
        boots.append(m[i].std(ddof=1) / s[i].std(ddof=1))
    lo, hi = np.quantile(boots, [0.005, 0.995])
    se_scale = fits[0][k].std_error
    print(f"{k}: trials {T} sd(single)/SE {s.std(ddof=1)/se_scale:.4f} ratio {ratio:.3f} 99% [{lo:.3f}, {hi:.3f}]")
