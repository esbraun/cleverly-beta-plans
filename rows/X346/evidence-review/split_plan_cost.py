"""Time of one settings copy of an estimator that holds a split of n rows as a tuple of labels."""
import time
from cleverly.estimators import TMLE
from cleverly.learners._settled import settled
for n in (1_000, 100_000):
    e = TMLE(estimands=("ate",)); e.split_plan = (tuple(i % 5 for i in range(n)),); t = time.perf_counter(); settled(e); print(n, "rows", round((time.perf_counter() - t) * 1e3, 2), "ms")
