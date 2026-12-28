"""The two-visit law of the fold-average test, with the folds, weights and fold policies free."""
import sys, os, warnings
sys.path.insert(0, os.environ.get("CLEVERLY_TREE", "."))
import numpy as np
from sklearn.dummy import DummyClassifier
from cleverly.interventions import FittedPolicy, ModifiedPolicy, Randomizer
from cleverly.learners.crossfit import Folds
from cleverly.longitudinal import LTMLE, SDR, DynamicRegimen
import cleverly.longitudinal.estimator as est
from tests.unit._unseen_history_support import Moved, Saturated, quiet, table

SHIPPED = est._SequentialEstimator._folds
natural = ModifiedPolicy("as is", apply=lambda a, h: np.asarray(a), policy_kind="known")

def start(late):
    r = Randomizer((0, 1), (1 - late, late)) if late else Randomizer((0, 1), (1 - 1e-300, 1e-300))
    return ModifiedPolicy(f"start {late}", apply=lambda a, h, e: np.maximum(np.asarray(a), e),
                          randomizer=r, policy_kind="known")

def by_fold(late):
    it = iter(late)
    return FittedPolicy("chosen", fit=lambda h: start(next(it)), target="fold_average")

def at(first, second):
    return lambda x: (x[:, 1] == first) & (x[:, 2] == second)

def law(counts=((0, 0, 600), (1, 0, 300), (1, 1, 300)), seed=3):
    frame = table({(a, b): n for a, b, n in counts}, seed=seed).sample(frac=1, random_state=0)
    return frame.reset_index(drop=True)

def fit(route, frame, late, *, owner=None, eps=0.0, at=None, weights="weight", other=None, **kw):
    if owner is None:
        est._SequentialEstimator._folds = SHIPPED
    else:
        folds = Folds(assignment=owner, n_folds=int(owner.max()) + 1)
        est._SequentialEstimator._folds = lambda self, data, seed=None: folds
    regs = {"q": DynamicRegimen("q", (natural, by_fold(late)))}
    if other is not None:
        regs["other"] = DynamicRegimen("other", (natural, other))
    opts = dict(n_folds=len(late), treatment_learner=DummyClassifier(), pseudo_learner=Saturated(),
                outcome_learner=Moved(at, eps), random_state=0)
    opts.update({k: kw.pop(k) for k in list(kw) if k in ("random_state", "g_bounds")})
    return quiet(lambda: route(regs, **opts).fit(frame, outcome="Y", treatment=["A1", "A2"],
                                                 baseline=["W"], weights=weights, **kw))
