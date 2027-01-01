"""X419 review. Exact zero and rounding, with cleverly's own ensemble of two majority learners."""
import numpy as np, pandas as pd, warnings; warnings.simplefilter("ignore")
from sklearn.dummy import DummyClassifier as D
from cleverly.estimators import TMLE
from cleverly.learners import SuperLearner
import inspect; print(str(inspect.signature(SuperLearner))[:400])
r = np.random.default_rng(3); n = 300; x = r.normal(size=n)
for q in (.15, .85):
    a = (r.random(n) < q)*1; y = r.binomial(1, .5, n)*1.
    for lib in ([("a", D(strategy="most_frequent")), ("b", D(strategy="most_frequent"))], [D(strategy="most_frequent")]*3):
        try:
            f = TMLE(cross_fit=False, estimands=("att","atc"), treatment_learner=SuperLearner(lib), outcome_learner=D(), random_state=1).fit(pd.DataFrame(dict(X=x,A=a,Y=y)), outcome="Y", treatment="A", covariates=["X"]).single()
            print(q, "max per arm", f.nuisance.propensity.values.max(axis=0)); break
        except Exception as e: print(type(e).__name__, str(e)[:200])
