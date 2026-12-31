"""ParametricMechanism refuses fits whose maximum exists: the Newton steps stall at rounding size."""
import warnings
import numpy as np
from scipy.special import expit
import cleverly.learners.parametric as P
warnings.simplefilter("ignore")
def count(centre, spread, n, reps=200):
    bad = 0; example = None
    for seed in range(reps):
        rng = np.random.default_rng(seed)
        w = rng.normal(size=n)
        q = expit(centre + spread * w)
        a = rng.binomial(1, expit(w))
        try:
            P.ParametricMechanism().fit(q[:, None], a)
        except Exception as error:
            bad += 1
            if example is None: example = (seed, str(error)[:70])
    return bad, example
for centre in (0.0, -4.0, -7.0, -9.0):
    for spread in (0.1, 0.3, 1.0):
        print(centre, spread, count(centre, spread, 400))
