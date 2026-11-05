import time, warnings, numpy as np
warnings.filterwarnings("ignore")
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import SplineTransformer, StandardScaler
from sklearn.linear_model import LogisticRegression, LinearRegression, LogisticRegressionCV, LassoCV
from sklearn.ensemble import HistGradientBoostingClassifier
hgb = dict(max_depth=3, learning_rate=0.05, l2_regularization=1.0, early_stopping=False, max_iter=200, random_state=0)
rng = np.random.default_rng(0)
for d, n in ((3, 2000), (20, 2000)):
    X = rng.uniform(-1, 1, (n, d + 1)); X[:, 0] = rng.binomial(1, 0.5, n)
    y = rng.binomial(1, 1 / (1 + np.exp(-X[:, 1])))
    cands = {"spline": Pipeline([("s", SplineTransformer(n_knots=5, degree=3)), ("m", LogisticRegression(max_iter=1000))]),
             "hgb": HistGradientBoostingClassifier(**hgb),
             "lasso_saga": Pipeline([("s", StandardScaler()), ("m", LogisticRegressionCV(Cs=np.logspace(-3, 2, 8), cv=5, penalty="l1", solver="saga", scoring="neg_log_loss", max_iter=2000, random_state=0))]),
             "lasso_liblinear": Pipeline([("s", StandardScaler()), ("m", LogisticRegressionCV(Cs=np.logspace(-3, 2, 8), cv=5, penalty="l1", solver="liblinear", scoring="neg_log_loss", random_state=0))])}
    for k, est in cands.items():
        t = time.perf_counter(); est.fit(X, y); print(f"d={d} n={n} {k}: {time.perf_counter()-t:.3f} s")
