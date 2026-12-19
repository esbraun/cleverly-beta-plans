"""Individual seeded fits. These are label checks, never a coverage simulation."""
import platform
import warnings
from importlib.metadata import version
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from cleverly import CausalStudy, PointTreatment, ATE

print(platform.platform(), platform.python_version())
print({p:version(p) for p in ('numpy','pandas','scipy','scikit-learn','cleverly')})
for n, p, alpha, g in [(1000,2,.05,.01), (80,2,.05,.01), (450,2,.05,.01), (1000,2,.001,.01),
                        (1000,100,.05,.01), (1000,2,.05,.35)]:
    rng = np.random.default_rng(712)
    x = rng.normal(size=(n,p))
    a = rng.binomial(1, 1 / (1 + np.exp(-.3*x[:,0])))
    y = rng.binomial(1, 1 / (1 + np.exp(-.4*x[:,1]-.3*a)))
    cols = tuple(f"x{i}" for i in range(p))
    d = pd.DataFrame(x, columns=cols).assign(A=a, Y=y)
    q = CausalStudy(d, design=PointTreatment(outcome="Y", treatment="A", adjustment=cols)).identify(ATE(reference=0))
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        r = q.estimate(outcome_learner=LogisticRegression(C=np.inf),
                       treatment_learner=LogisticRegression(C=np.inf),
                       cross_fit=False, random_state=712, alpha=alpha, g_bounds=(g, 1-g))
    e = r["ate"]
    expected = "supported" if (n,p,alpha,g)==(1000,2,.05,.01) else "experimental or explicit scope warning"
    print(n,p,alpha,g,"expect",expected,"observed",e.support,"CI",e.ci,"warnings",[str(u.message) for u in w if not issubclass(u.category,FutureWarning)])
    if n in (80,450) or alpha != .05: print(r.summary())


for opts in (dict(n_folds=3), dict(n_folds=10), dict(cross_fit=False, submodel_alpha=.65)):
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        r = q.estimate(outcome_learner=LogisticRegression(C=np.inf),
                       treatment_learner=LogisticRegression(C=np.inf),
                       random_state=712, g_bounds=(.01, .99), **opts)
    e = r["ate"]
    print(opts, "expect supported at default else scope warning if unmeasured",
          "observed", e.support, "CI", e.ci, "warnings",
          [str(u.message) for u in w if not issubclass(u.category, FutureWarning)])
