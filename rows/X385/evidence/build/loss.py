"""An upper count fixes neither a bootstrap input nor a paired omission."""
from scipy.stats import beta
from math import ceil
import numpy as np

upper = beta.ppf(.99, 1, 400)
n = 1200
k = ceil(n * upper)
error = np.r_[np.tile([-1., 1.], (n-k)//2), np.full(k, 5.)]
assert len(error) == n
for omit in (slice(400, 400+k), slice(n-k, n)):
    kept = np.delete(error, omit)
    print("omit", k, "mean", kept.mean(), "SD", kept.std(ddof=1))
