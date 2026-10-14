"""X46 rev 2.1 (review2 m5): repeat-stability power on law I at n = 40,000 (IPSI).

One fixed sample; T trials over 4 workers; trial t draws three fold seeds from
CrossFitPlan(n_folds=5, random_state=1000 + t, repeats=3).seeds(); single = draw 0, median =
median of the three. Reports the spread ratio and a 99% paired bootstrap interval per name.
Usage: stability_I40000.py T
"""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[v] = "1"
import sys, warnings
from multiprocessing import Pool
import numpy as np
sys.path.insert(0, "/home/claude/cleverly-tmle")
sys.path.insert(0, "/home/claude/cleverly-beta-plans/_x46/rem")
from cleverly.learners.crossfit import CrossFitPlan
from tests import discrete_law_longitudinal_incremental as law
import pilot3

NAMES = ["ate_regimen[odds x2 vs natural course]", "ate_regimen[odds x0.5 vs natural course]",
         "ey_regimen[natural course]"]
FRAME = law.sample(law.LAW_A, 40000, 46_300_101)


def trial(t):
    warnings.simplefilter("ignore")
    seeds = CrossFitPlan(n_folds=5, random_state=1000 + t, repeats=3).seeds()
    fits = [pilot3.fit_at("I", FRAME, s) for s in seeds]
    return {k: ([f[k].psi for f in fits], fits[0][k].std_error) for k in NAMES}


if __name__ == "__main__":
    T = int(sys.argv[1])
    with Pool(4) as pool:
        out = pool.map(trial, range(T))
    rng = np.random.default_rng(0)
    for k in NAMES:
        p = np.array([o[k][0] for o in out]); se = out[0][k][1]
        s, m = p[:, 0], np.median(p, axis=1)
        if s.std() == 0:
            print(f"{k}: trials {T} single-draw spread is exactly 0; ratio undefined"); continue
        ratio = m.std(ddof=1) / s.std(ddof=1)
        boots = []
        for _ in range(4000):
            i = rng.integers(0, T, T)
            boots.append(m[i].std(ddof=1) / s[i].std(ddof=1))
        lo, hi = np.quantile(boots, [0.005, 0.995])
        # projection to 400 trials: interval half-widths scale as sqrt(T/400)
        b = np.log(np.array(boots)); c = np.log(ratio)
        hi400 = np.exp(c + (np.quantile(b, 0.995) - c) * np.sqrt(T / 400))
        print(f"{k}: trials {T} sd(single)/SE {s.std(ddof=1)/se:.4f} ratio {ratio:.3f} "
              f"99% [{lo:.3f}, {hi:.3f}]; projected upper end at 400 trials {hi400:.3f}", flush=True)
