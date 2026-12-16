"""Counting instrumentation: wraps fit on the sklearn classes the probes and the default library use."""
import collections, functools
import sklearn.linear_model as lm, sklearn.ensemble as ens
COUNTS = collections.Counter()
_CLASSES = [lm.LinearRegression, lm.LogisticRegression, lm.LassoCV, lm.LogisticRegressionCV, lm.Ridge,
            ens.HistGradientBoostingRegressor, ens.HistGradientBoostingClassifier,
            ens.RandomForestRegressor, ens.RandomForestClassifier]
def _wrap(cls):
    orig = cls.fit
    if getattr(orig, "_x147", False):
        return
    @functools.wraps(orig)
    def fit(self, *a, **k):
        COUNTS[type(self).__name__] += 1
        return orig(self, *a, **k)
    fit._x147 = True
    cls.fit = fit
for c in _CLASSES:
    _wrap(c)
def reset():
    COUNTS.clear()
def total():
    return sum(COUNTS.values())
