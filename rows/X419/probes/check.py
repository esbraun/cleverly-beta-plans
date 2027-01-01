import warnings
import numpy as np
import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from cleverly.estimators import TMLE


def fit(i, target, g, p=.2, n=500, **kw):
    rng = np.random.default_rng([419170936, i, 59, 3])
    x = rng.normal(size=n)
    a = rng.binomial(1, 1/(1+(1-p)/p*np.exp(-.5*x)))
    if target == "atc":
        a = 1-a
    y = rng.binomial(1, 1/(1+np.exp(.8-.5*a-.8*x)))
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        f = TMLE(estimands=(target,), treatment_learner=g,
                 outcome_by_arm=True, outcome_learner=DummyClassifier(),
                 random_state=419170936, **kw).fit(
            pd.DataFrame(dict(X=x, A=a, Y=y.astype(float))),
            outcome="Y", treatment="A", covariates=["X"]).single()
    return f, f.nuisance.propensity.values[:, int(target == "att")].sum(), sorted(
        {v.category.__name__ for v in w})


if __name__ == "__main__":
    for t in ("att", "atc"):
        for g in (DummyClassifier(strategy="most_frequent"), LogisticRegression()):
            f, m, w = fit(0, t, g, cross_fit=False, calibrate_propensity=False)
            e = f[t]
            print(t, m, e.psi, e.ci, e.inference, w)
            print(e.support.label)
    import time
    from collections import Counter
    start = time.process_time()
    for p, n in ((.2, 500), (.05, 100)):
        for g in (LogisticRegression(), DecisionTreeClassifier(),
                  DummyClassifier(strategy="most_frequent")):
            counts = Counter()
            for i in range(600 if p == .05 and isinstance(g, DecisionTreeClassifier) else 40):
                try:
                    f, m, w = fit(i, "att", g, p, n, cross_fit=True, n_folds=5)
                except (ValueError, RuntimeError) as err:
                    counts[type(err).__name__] += 1
                    continue
                e = f["att"]
                counts[bool(m == 0), e.supplies_inference] += 1
                if m == 0 and e.supplies_inference and counts[True, True] == 1:
                    print(i, e.psi, e.ci, e.inference, e.support.label, w)
            print(p, n, type(g).__name__, counts, flush=True)
    print(time.process_time()-start)
