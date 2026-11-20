"""J2d cost check (plan: the guard's own cost at 100k, fit_counts plus predict, median of 5 <= 1 ms).

Usage: PYTHONPATH=<worktree>/src python cost.py N > cost.out.  Wraps _memory_guard.check_fit so each call
is timed (fit_counts + predict + the budget read) five times on the prepared panel, then stops the fit."""
import os, statistics, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "2026-11-19-j2d", "rev9"))
from cleverly.longitudinal import _memory_guard as mg
from cases import build

class Stop(Exception):
    pass

laps = []
real = mg.check_fit
def timed(estimator, data, **counts):
    for _ in range(int(os.environ.get("J2D_LAPS", "5"))):  # rev 11d finding 4: 1,000 calls
        t = time.perf_counter()
        try:  # a refusal (the sdr 10-fold 4-worker case at 100k on a 16 GiB container) is timed too
            real(estimator, data, **counts)
        except mg.LongitudinalMemoryError:
            pass
        laps.append(time.perf_counter() - t)
    raise Stop

import cleverly.longitudinal.estimator as est
est._memory_guard.check_fit = timed
n = int(sys.argv[1])
CASES = [dict(est="ltmle_surv", T=8, R=4, folds=3, H=8), dict(est="sdr", T=8, R=4, folds=10, H=1, n_jobs=4),
         dict(est="ipsi", T=8, R=4, folds=3, H=1), dict(est="mtp", T=4, R=2, folds=3, H=1, B=20),
         dict(est="hz_point", T=8, R=2, folds=3, H=8, J=2), dict(est="hz_back", T=4, R=2, folds=3, H=4),
         dict(est="hz_path", T=8, R=2, folds=3, H=8), dict(est="hz_separable", T=8, R=4, folds=3, H=8, J=2)]
worst = 0.0
for case in CASES:
    laps.clear()
    _, call = build(case, n)
    try:
        call()
    except Stop:
        pass
    med = statistics.median(laps) * 1e3
    worst = max(worst, med)
    print(f"{case['est']:13s} n {n} calls {len(laps)} median {med:.3f} ms  max {max(laps) * 1e3:.3f} ms", flush=True)
print(f"worst median {worst:.3f} ms; bound 1 ms: {'pass' if worst <= 1 else 'FAIL'}")
