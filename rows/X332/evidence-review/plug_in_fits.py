"""The plug-in rule with library, tuned and per-arm learners on small, clustered and rare samples."""
from small_fits import *
from sklearn.linear_model import LogisticRegressionCV, LassoCV, RidgeCV
from sklearn.model_selection import GridSearchCV
from sklearn.neighbors import KNeighborsRegressor, KNeighborsClassifier
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from cleverly.learners import SuperLearner
sl_b = lambda: SuperLearner([LogisticRegression(), LogisticRegression(C=.01)], task="classification") 
sl_c = lambda: SuperLearner([LinearRegression(), DecisionTreeRegressor(max_depth=2)], task="regression")
B = dict(sl=sl_b, lrcv=lambda: LogisticRegressionCV(cv=3), grid=lambda: GridSearchCV(LogisticRegression(), {"C": [.1, 1]}, cv=5), rf=lambda: RandomForestClassifier(20, random_state=0), knn=lambda: KNeighborsClassifier(9))
C = dict(sl=sl_c, lasso=lambda: LassoCV(cv=5), grid=lambda: GridSearchCV(RidgeCV(), {"alphas": [[.1], [1]]}, cv=5), knn=lambda: KNeighborsRegressor(9))
def rare_y(n, seed, py, **k):
    d = frame(n, seed, True, **k); d["Y"] = np.random.default_rng(seed + 99).binomial(1, py, n).astype(float); return d
for by in (False, True):
    for V in (3, 5):
        for name, L in B.items():
            for n, py in ((30, .5), (100, .05), (200, .03), (300, .02)):
                for s in range(3):
                    attempt(f"plug-b {name} by={by} V={V} n={n} py={py} s={s}", rare_y(n, s, py), "plug", V, outcome_learner=L(), outcome_by_arm=by)
        for name, L in C.items():
            for n, pa in ((24, .5), (40, .5), (200, .03), (300, .05)):
                for s in range(3):
                    attempt(f"plug-c {name} by={by} V={V} n={n} pa={pa} s={s}", frame(n, s, False, pa), "plug", V, outcome_learner=L(), outcome_by_arm=by)
            for c in (3, 4, 5, 6):
                attempt(f"plug-cl {name} by={by} V={V} c={c}", frame(300, 1, False, clusters=c), "plug", V, outcome_learner=L(), outcome_by_arm=by, cv_evaluation=False)
