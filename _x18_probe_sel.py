import sys; sys.path.insert(0, ".")
from sklearn.dummy import DummyRegressor
from cleverly.datasets import make_linear_ate, make_binary_outcome
from cleverly.estimators import CTMLE
from tests.conftest import FAST_KWARGS
for n, seed in ((300, 21), (500, 21), (300, 5)):
    frame, _ = make_linear_ate(n=n, seed=seed)
    for cands in ([("W1",), ("W1", "W2", "W3", "W4")], [(), ("W1", "W2", "W3", "W4")]):
        for out in ("fast", "dummy"):
            kw = {**FAST_KWARGS, "estimands": ("ate",), "cross_fit": False, "selection_folds": 3}
            if out == "dummy":
                kw["outcome_learner"] = DummyRegressor()
            r = CTMLE(**kw, strategy="discrete", candidates=cands).fit(frame, outcome="Y", treatment="A").single()
            sel = r.extra["ctmle"]
            print(n, seed, cands, out, sel.selected_covariates, sel.cv_risk)
