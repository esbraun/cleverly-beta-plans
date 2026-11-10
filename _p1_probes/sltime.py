import time, numpy as np
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import SplineTransformer, StandardScaler
from sklearn.linear_model import LogisticRegression, LinearRegression, LogisticRegressionCV, LassoCV
from sklearn.ensemble import HistGradientBoostingClassifier, HistGradientBoostingRegressor
from cleverly import SuperLearner
def lib(task, d):
    hgb = dict(max_depth=3, learning_rate=0.05, l2_regularization=1.0, early_stopping=False, max_iter=200, random_state=0)
    if task == "classification":
        return [("spline", Pipeline([("s", SplineTransformer(n_knots=5, degree=3)), ("m", LogisticRegression(C=1.0, max_iter=1000))])),
                ("hgb", HistGradientBoostingClassifier(**hgb)),
                ("lasso", Pipeline([("s", StandardScaler()), ("m", LogisticRegressionCV(Cs=np.logspace(-3, 2, 8), cv=5, penalty="l1", solver="saga", scoring="neg_log_loss", max_iter=2000, random_state=0))]))]
    return [("spline", Pipeline([("s", SplineTransformer(n_knots=5, degree=3)), ("m", LinearRegression())])),
            ("hgb", HistGradientBoostingRegressor(**hgb)),
            ("lasso", Pipeline([("s", StandardScaler()), ("m", LassoCV(cv=5, max_iter=5000, random_state=0))]))]
rng = np.random.default_rng(0)
for d, n in ((3, 2000), (3, 4000), (20, 2000), (20, 4000)):
    X = rng.uniform(-1, 1, (n, d + 1)); X[:, 0] = rng.binomial(1, 0.5, n)
    yb = rng.binomial(1, 1 / (1 + np.exp(-X[:, 1]))).astype(float)
    yc = X[:, 1] + rng.normal(size=n)
    for task, y, kw in (("classification", yb, dict(meta_learner="nnloglik", clip=(0.01, 0.99))), ("regression", yc, dict(meta_learner="nnls"))):
        sl = SuperLearner(lib(task, d), task=task, n_folds=5, random_state=0, **kw)
        t = time.perf_counter(); sl.fit(X, y); dt = time.perf_counter() - t
        print(f"d={d} n={n} {task}: SuperLearner(3 candidates, 5 inner folds) fit {dt:.2f} s")
