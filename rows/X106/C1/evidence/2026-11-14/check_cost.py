"""The in-process cost of the memory check at n = 1,000, the fixture of bench.py.

Times peak_bytes + largest_fold + check_memory (budget None, so available_memory() is read)
over 2,000 calls after 50 warm-up calls, in the candidate worktree (PYTHONPATH).
"""
import json, time
import numpy as np
from cleverly.survival import _memory
rng = np.random.default_rng(20261114)
folds = rng.integers(0, 3, 1000)
def once():
    est = _memory.peak_bytes(1000, 1, 599, 2, covariates=1, fold_size=_memory.largest_fold(folds, 1000),
                             simultaneous=False, n_multiplier=10000)
    _memory.check_memory(est, None)
for _ in range(50): once()
times = []
for _ in range(2000):
    t = time.perf_counter(); once(); times.append(time.perf_counter() - t)
times.sort()
print(json.dumps(dict(file=_memory.__file__, calls=2000, median_s=times[1000], p99_s=times[1980], max_s=times[-1])))
