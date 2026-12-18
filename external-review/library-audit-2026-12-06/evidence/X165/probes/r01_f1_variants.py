import warnings, sys
import numpy as np, pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier, HistGradientBoostingRegressor
from cleverly.longitudinal import StructuralNestedMean
from cleverly.learners import GLM
import cleverly.longitudinal.structural as S
orig = S._smallest_eigenvalue
def spy(block):
    print("   raw diag", np.round(np.diag(block), 8), "std eig", round(orig(block), 5)); return orig(block)
S._smallest_eigenvalue = spy
def law(seed, n=4000):
    rng = np.random.default_rng(seed)
    W = rng.normal(size=n); A1 = rng.binomial(1, 1 / (1 + np.exp(-W)))
    L2 = W + A1 + rng.normal(size=n)
    A2 = np.where(A1 == 1, 1, rng.binomial(1, 1 / (1 + np.exp(-0.5 * L2))))
    Y = W + L2 + 1.0 * A1 + (0.5 + 0.7 * A1) * A2 + rng.normal(size=n)
    return pd.DataFrame(dict(W=W, A1=A1, L2=L2, A2=A2, Y=Y))
kw = dict(outcome="Y", treatment=["A1", "A2"], baseline=["W"], time_varying=[[], ["L2"]], family="gaussian")
from catboost import CatBoostClassifier, CatBoostRegressor
from sklearn.linear_model import LogisticRegression, LinearRegression
lrn = {
 "GLM": (GLM(), GLM(family="binomial")),
 "sk-logit+linreg": (LinearRegression(), LogisticRegression()),
 "CatBoost": (CatBoostRegressor(iterations=200, verbose=0, allow_writing_files=False, random_seed=0, thread_count=1),
              CatBoostClassifier(iterations=200, verbose=0, allow_writing_files=False, random_seed=0, thread_count=1)),
}
f = law(0)
for name in sys.argv[1:]:
    ol, tl = lrn[name]
    for folds in (5, 1):
        print(name, "folds", folds)
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter("always")
            try:
                r = StructuralNestedMean({"a": 1, "n": 0}, reference="n", blip_features={1: [], 2: ["A1"]},
                    outcome_learner=ol, treatment_learner=tl, n_folds=folds, random_state=0).fit(f, **kw)
                print(r.to_frame()[["estimand", "psi", "std_err", "support"]].to_string())
            except Exception as e:
                print("  ", type(e).__name__, str(e)[:300])
            print("  warnings:", [f"{x.category.__name__}: {str(x.message)[:150]}" for x in w][:4])
