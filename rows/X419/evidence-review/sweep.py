"""X419 review. The plan's placement: a check at the end of _retarget_detailed, prototype of section 2 (pooled rows only)."""
import numpy as np, pandas as pd, warnings, collections
from sklearn.dummy import DummyClassifier as D
from cleverly.estimators import TMLE
import sys; T = sys.modules["cleverly.estimators.tmle"]
from cleverly.exceptions import PositivityWarning
old = T.TMLE._retarget_detailed
def new(self, data, nuisance, **k):
    out = old(self, data, nuisance, **k)
    if k.get("classification") is not None and nuisance.treatment_mechanism != "known":
        g = nuisance.propensity.values
        names = [s for s, c in (("ATT",1),("ATC",0)) if s.lower() in self._groups(k["estimands"], data) and not g[data.weights>0, c].any()]
        if names:
            i = k.get("repeat")
            T._warn(f"{names} zero group{'' if i is None else f', repeat {i+1}'}", PositivityWarning, stacklevel=3)
    return out
T.TMLE._retarget_detailed = new
r = np.random.default_rng(3); n = 300
x = r.normal(size=n); a = (r.random(n) < .2).astype(int); y = r.binomial(1, .5, n)*1.
def count(label, call):
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always"); out = call()
    c = collections.Counter(str(v.message) for v in w if "zero group" in str(v.message)); print(label, sum(c.values()), dict(c)); return out
f = count("fit, 3 repeats:", lambda: TMLE(cross_fit=True, n_folds=5, repeats=3, estimands=("att",), treatment_learner=D(strategy="most_frequent"), outcome_learner=D(), random_state=1).fit(
  pd.DataFrame(dict(X=x,A=a,Y=y)), outcome="Y", treatment="A", covariates=["X"])).single()
for name in ("truncation_curve",):
    for holder in (f.diagnostics, getattr(f, "sensitivity", None)):
        if hasattr(holder, name):
            count(name + ":", getattr(holder, name)); break
print("sensitivity ops:", [m for m in dir(getattr(f, "sensitivity", f)) if not m.startswith("_")][:40])
