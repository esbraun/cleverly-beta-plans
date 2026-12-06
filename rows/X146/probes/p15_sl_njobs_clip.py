"""X146 probe 15: SuperLearner n_jobs equality (P36) and clip (P37).

Run: python -I p15_sl_njobs_clip.py
"""

import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression

from cleverly import SuperLearner

rng = np.random.default_rng(0)
x = rng.normal(size=(800, 4))
y = np.clip(0.5 + 0.3 * x[:, 0] + 0.2 * rng.normal(size=800), -0.2, 1.2)
lib = [("lin", LinearRegression()), ("rf", RandomForestRegressor(n_estimators=30, random_state=0))]
one = SuperLearner(library=lib, n_folds=4, random_state=1, n_jobs=1).fit(x, y)
two = SuperLearner(library=lib, n_folds=4, random_state=1, n_jobs=2).fit(x, y)
print("n_jobs equal weights", np.array_equal(one.coef_, two.coef_), "equal predictions", np.array_equal(one.predict(x), two.predict(x)))
clipped = SuperLearner(library=lib, n_folds=4, random_state=1, clip=(0.0, 1.0)).fit(x, y)
p = clipped.predict(rng.normal(scale=3, size=(500, 4)))
print("clip range", float(p.min()), float(p.max()))
