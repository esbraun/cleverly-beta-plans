"""Add to tests/unit/test_unseen_history_share.py: only a fold-average target weighs the folds."""
import numpy as np, pandas as pd, pytest
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.interventions import DoseQuantile, ModifiedPolicy, Randomizer, Shift
from cleverly.learners.crossfit import Folds
from cleverly.longitudinal import LTMLE, SDR, DynamicRegimen
from tests.unit._unseen_history_support import quiet


@pytest.mark.parametrize("route", [LTMLE, SDR])
def test_a_population_target_keeps_the_ordinary_weights(route, monkeypatch) -> None:
    """A cap tuned for the population has a plan per fold too, and its estimate is one mean."""
    rng, n = np.random.default_rng(1), 1200
    owner = np.repeat([0, 1, 2], [600, 300, 300])
    first = rng.binomial(1, np.array([0.3, 0.5, 0.7])[owner])
    last = first * rng.binomial(1, 0.5, n)
    frame = pd.DataFrame({"W": rng.normal(size=n), "A1": first, "D": rng.normal(size=n), "A3": last})
    frame["Y"] = rng.binomial(1, 0.3 + 0.2 * last)
    folds = Folds(assignment=owner, n_folds=3)
    monkeypatch.setattr(
        "cleverly.longitudinal.estimator._SequentialEstimator._folds",
        lambda self, data, seed=None: folds,
    )
    natural = ModifiedPolicy("as is", apply=lambda a, h: np.asarray(a), policy_kind="known")
    late = ModifiedPolicy(
        "late",
        apply=lambda a, h, e: np.maximum(np.asarray(a), e),
        randomizer=Randomizer((0, 1), (0.7, 0.3)),
        policy_kind="known",
    )
    share = {}
    for target in ("population", "fold_average"):
        plan = (natural, Shift(0.2, cap=DoseQuantile(0.9), target=target), late)
        estimator = route(
            {"q": DynamicRegimen("q", plan)},
            n_folds=3,
            treatment_learner=LogisticRegression(),
            outcome_learner=LinearRegression(),
            pseudo_learner=LinearRegression(),
            density_bins=20,
            random_state=0,
        )
        result = quiet(
            lambda: estimator.fit(  # noqa: B023
                frame,
                outcome="Y",
                treatment=["A1", "D", "A3"],
                baseline=["W"],
                continuous_treatment=["D"],
            )
        )
        share[target] = next(iter(result.fits.values())).unseen_history.share
    unit = 0.3 * (first == 0)
    assert share["population"] == pytest.approx(unit.mean(), rel=0.04)
    by_fold = np.mean([unit[owner == k].mean() for k in range(3)])
    assert share["fold_average"] == pytest.approx(by_fold, rel=0.04)
