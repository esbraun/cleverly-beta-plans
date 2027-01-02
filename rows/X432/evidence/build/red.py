"""A dose with weight zero cannot extend the observed range or supply an atom."""

import warnings
from typing import Any

import numpy as np
import pandas as pd
import pytest
from scipy.special import expit

from cleverly.exceptions import DataError


def _excluded_doses() -> tuple[pd.DataFrame, pd.DataFrame]:
    """A sample, and the same sample with rows of weight zero whose doses lie far outside it."""
    rng = np.random.default_rng(421_001)
    n, extra = 400, 40
    w = rng.normal(size=n)
    a = 2.5 + 0.5 * w + rng.normal(size=n)
    frame = pd.DataFrame(
        {
            "W": w,
            "A": a,
            "B": 2.0 + 0.3 * a + rng.normal(size=n),
            "M": np.where(rng.random(n) < 0.3, 0.0, a),
            "F": rng.integers(0, 2, n).astype(float),
            "Y": rng.binomial(1, expit(-0.8 + 0.3 * a + 0.3 * w)),
            "wt": 1.05 + 0.3 * (np.arange(n) % 3),
        }
    )
    padding = frame.iloc[:extra].assign(wt=0.0, Y=1 - frame.Y.iloc[:extra])
    for name in ("A", "B", "M"):
        padding[name] = rng.uniform(-9.0, 14.0, extra)
    return frame, pd.concat([frame, padding], ignore_index=True)


def _fit(frame: pd.DataFrame, route: str, ratio: str = "classifier") -> Any:
    from sklearn.linear_model import LinearRegression, LogisticRegression

    from cleverly.data import CausalData
    from cleverly.estimators import TMLE
    from cleverly.interventions import JointPolicy, Scale, Shift
    from cleverly.longitudinal import LTMLE, SDR
    from cleverly.msm import MSM

    learner = LogisticRegression(C=np.inf, max_iter=5000, tol=1e-10)
    shared = {
        "outcome_learner": learner,
        "treatment_learner": learner,
        "random_state": 421,
        "simultaneous": False,
    }
    natural, up = Shift(0.0, cap=None), Shift(0.2, cap=None)
    joint = JointPolicy("up", components={"A": up}, policy_kind="known")

    if route.startswith("curve"):
        from cleverly.estimators.dose_response import DoseResponse, DoseResponseTMLE

        return DoseResponseTMLE(
            DoseResponse.spanning((1.5, 3.5), 3, fractions=(0.3,)),
            outcome_learner=learner,
            treatment_learner=learner,
            random_state=421,
            cross_fit=False,
        ).fit(
            frame,
            outcome="Y",
            treatment="A",
            covariates=["W", "F"],
            weights="wt",
            strata=["F"] if route == "curve_strata" else None,
        )
    if route in ("LTMLE", "SDR", "panel"):
        first: Any = (["F", "A"]) if route == "panel" else "A"
        same: Any = JointPolicy("same", components={}, policy_kind="known")
        plans = (
            {"same": [same, natural], "up": [joint, up]}
            if route == "panel"
            else {"same": natural, "up": up}
        )
        return (SDR if route == "SDR" else LTMLE)(
            plans,
            reference="same",
            pseudo_learner=LinearRegression(),
            n_folds=1,
            ratio=ratio,
            **shared,
        ).fit(
            frame,
            outcome="Y",
            treatment=[first, "B"],
            baseline=["W"],
            time_varying=[[], []],
            continuous_treatment=["A", "B"],
            weights="wt",
        )
    declared: dict[str, Any] = {"treatment": "M" if route == "atoms" else "A"}
    if route == "joint":
        declared = {"treatment": ["F", "A"], "continuous_treatment": ["A"]}
    else:
        declared["treatment_kind"] = "continuous"
    policies = {"atoms": [Scale(1.1, cap=None)], "joint": [joint]}.get(route, [up])
    target: dict[str, Any] = (
        {"msm": MSM.linear(doses=(1.5, 2.5, 3.5))}
        if route == "msm"
        else {"policies": policies, "ratio": ratio}
    )
    data = CausalData.from_frame(frame, outcome="Y", covariates=["W"], weights="wt", **declared)
    atoms = {"dose_atoms": [0.0]} if route == "atoms" else {}
    return TMLE(**target, cross_fit=False, **shared).fit(data, **atoms).single()


@pytest.mark.parametrize(
    ("route", "ratio"),
    [
        (r, k)
        for r in ("policy", "atoms", "joint", "LTMLE", "SDR", "panel")
        for k in ("density", "classifier")
    ]
    + [(r, "density") for r in ("msm", "curve", "curve_strata")],
)
def test_excluded_doses_reach_no_decision_of_a_density_route(route: str, ratio: str) -> None:
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        alone, padded = (_fit(frame, route, ratio) for frame in _excluded_doses())
    n = 400
    for name, expected in alone.estimates.items():
        actual = padded.estimates[name]
        assert abs(actual.psi - expected.psi) < 1e-4 * expected.std_error
        curve = np.asarray(actual.influence_curve)
        np.testing.assert_array_equal(curve[n:], 0.0)
        np.testing.assert_allclose(
            curve[:n] * n / curve.size,
            expected.influence_curve,
            rtol=0,
            atol=1e-3 * np.std(expected.influence_curve),
        )
        assert actual.inference == expected.inference


def test_excluded_extremes_do_not_hide_excursions() -> None:
    def excursions(frame: pd.DataFrame) -> set[str]:
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            _fit(frame, "policy")
        return {str(w.message) for w in caught if "largest one observed" in str(w.message)}

    alone, padded = map(excursions, _excluded_doses())
    assert alone and alone == padded


@pytest.mark.parametrize("panel", [False, True])
@pytest.mark.parametrize("vector", [False, True])
@pytest.mark.parametrize("folds", [1, 5])
def test_excluded_atom_has_no_mass(panel: bool, vector: bool, folds: int) -> None:
    from cleverly.estimators import TMLE
    from cleverly.interventions import JointPolicy, Scale
    from cleverly.longitudinal import LTMLE
    from tests.dose_declarations import NeverFit

    _, frame = _excluded_doses()
    frame.loc[frame.wt == 0, "A"] = 0.0
    if folds == 5:
        # Exactly one positive row holds the atom. One training fold lacks it.
        frame.loc[0, "A"] = 0.0
    move = Scale(1.1, cap=None)
    policy = JointPolicy("up", components={"A": move}, policy_kind="known") if vector else move
    dose: Any = ["F", "A"] if vector else "A"
    options: dict[str, Any] = dict(
        treatment_learner=NeverFit(), outcome_learner=NeverFit(), random_state=421
    )
    match = "training rows of outer fold" if folds == 5 else "no row at risk"
    with pytest.raises(DataError, match=match):
        if panel:
            LTMLE({"up": policy}, n_folds=folds, pseudo_learner=NeverFit(), **options).fit(
                frame,
                outcome="Y",
                treatment=[dose],
                baseline=["W"],
                time_varying=[[]],
                continuous_treatment=["A"],
                weights="wt",
                dose_atoms={"A": (0.0,)},
            )
        else:
            TMLE(policies=[policy], cross_fit=folds > 1, n_folds=max(5, folds), **options).fit(
                frame,
                outcome="Y",
                treatment=dose,
                covariates=["W"],
                weights="wt",
                dose_atoms={"A": (0.0,)} if vector else (0.0,),
                **({"continuous_treatment": ["A"]} if vector else {"treatment_kind": "continuous"}),
            )
