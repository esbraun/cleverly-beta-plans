"""The point-treatment fit of a fitted policy, with the shipped splitter or a planted fold without weight."""
from fold_common import *
import traceback, warnings, pandas as pd
import cleverly
from cleverly.estimators.tmle import TMLE
from cleverly.interventions import Shift
from sklearn.linear_model import LinearRegression, LogisticRegression
rng = np.random.default_rng(0); n = 600
df = pd.DataFrame(dict(W=rng.normal(size=n))); df["A"] = df.W * .5 + rng.normal(size=n)
df["Y"] = rng.binomial(1, 1 / (1 + np.exp(-.3 * df.A))); owner = np.arange(n) % 3; df["w"] = np.where(owner == 1, 0., 1.)
TMLE._folds = lambda self, d, seed=None: Folds(assignment=owner, n_folds=3)
try:
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        r = TMLE(policies=[FittedPolicy("f", fit=lambda h: Shift(.2, cap=None), target="fold_average")], n_folds=3, outcome_learner=LogisticRegression(), random_state=0).fit(df, outcome="Y", treatment="A", covariates=["W"], weights="w", treatment_kind="continuous")
    print(r.single().estimates)
except Exception as x:
    own = [t for t in traceback.extract_tb(x.__traceback__) if "/cleverly/" in t.filename][-1]
    print(type(x).__name__, str(x)[:300], own.filename.split("/")[-1], own.lineno)
