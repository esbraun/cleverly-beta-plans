"""Small fits that each exercise one route, shared by the wrapper check and the fuzzer.

A :class:`Composition` names a law (``data.make`` keywords), a design, an estimand, a method and
the learner role of each keyword the fit takes. :func:`fit` runs it with a learner set; roles map
to the task each nuisance needs, so the same composition runs with L0, L1, the oracle or the
default library. The list is a starting set of routes, not the fuzzer's full grid (that is
``fuzzer.py``); rows add compositions for their own routes in their probes.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any

#: Learner keywords of ``estimate`` and the task of each, for a binary outcome. ``"outcome"``
#: follows the outcome's type.
ROLE_TASKS: dict[str, str] = {
    "outcome_learner": "outcome",
    "treatment_learner": "classification",
    "pseudo_learner": "regression",
    "censoring_learner": "classification",
    "missingness_learner": "classification",
    "intermediate_learner": "classification",
    "outcome_regression": "regression",  # outcome_learner where the route regresses a pseudo-outcome
}


@dataclass(frozen=True)
class Composition:
    name: str
    data: dict[str, Any]
    design: str  # class name in cleverly
    estimand: Callable[[], Any]
    method: str | Callable[[dict[str, Any]], Any] | None = None  # a name, or a factory of the learner set
    roles: tuple[str, ...] = ("outcome_learner", "treatment_learner")
    overrides: dict[str, Any] = field(default_factory=dict)
    design_extra: dict[str, Any] = field(default_factory=dict)
    dynamic_overrides: Callable[[Any], dict[str, Any]] | None = None  # from the frame
    binary_outcome: bool = True
    oracle: bool = False  # the oracle learners can read this route's designs

    def law(self, n: int, seed: int = 0) -> dict[str, Any]:
        return {**self.data, "n": n, "seed": seed, "n_truth": 20_000}


def _c() -> Any:
    import cleverly

    return cleverly


def _regimes() -> Any:
    return _c().RegimeContrast({"always": 1, "never": 0}, reference="never")


def _surv_regimes() -> Any:
    return _c().RegimeContrast({"arm1": 1, "arm0": 0}, reference="arm0", horizons=(5, 10))


def _shift() -> Any:
    from cleverly.interventions import Shift

    return _c().ModifiedTreatmentPolicy([Shift(0.5, cap=None)])


def _drtmle(learners: dict[str, Any]) -> Any:
    from sklearn.base import clone

    from cleverly.methods import DRTMLEMethod

    reg = learners["regression"]
    if reg is None:
        return DRTMLEMethod()
    return DRTMLEMethod(reduced_outcome_learner=clone(reg),
                        reduced_mechanism_residual_learner=clone(reg))


def _observed_range(frame: Any) -> dict[str, Any]:
    """A continuous outcome's observed range as q_bounds (the routes that rescale need one)."""
    return {"q_bounds": (float(frame["Y"].min()), float(frame["Y"].max()))}


COMPOSITIONS: tuple[Composition, ...] = (
    Composition("point-ate-crossfit", {"family": "point", "p": 20}, "PointTreatment",
                lambda: _c().ATE(), oracle=True),
    Composition("point-ate-insample", {"family": "point", "p": 20}, "PointTreatment",
                lambda: _c().ATE(), overrides={"cross_fit": False}, oracle=True),
    Composition("point-att", {"family": "point", "p": 20}, "PointTreatment",
                lambda: _c().ATT(), oracle=True),
    Composition("point-rr", {"family": "point", "p": 20}, "PointTreatment",
                lambda: _c().RiskRatio(), oracle=True),
    Composition("point-continuous-insample", {"family": "point", "p": 20, "outcome": "continuous"},
                "PointTreatment", lambda: _c().ATE(), overrides={"cross_fit": False},
                binary_outcome=False, oracle=True),
    Composition("point-bounded-crossfit", {"family": "point", "p": 20, "outcome": "bounded"},
                "PointTreatment", lambda: _c().ATE(), overrides={"q_bounds": (0.0, 1.0)},
                binary_outcome=False, oracle=True),
    Composition("point-multiarm", {"family": "point", "p": 20, "treatment": "multi"},
                "PointTreatment", lambda: _c().ATE(reference=0)),
    Composition("point-missing-outcome", {"family": "point", "p": 20, "missing_outcome": True},
                "PointTreatment", lambda: _c().ATE(),
                roles=("outcome_learner", "treatment_learner", "missingness_learner")),
    Composition("point-clustered", {"family": "point", "p": 20, "clusters": 60}, "PointTreatment",
                lambda: _c().ATE(), oracle=True),
    Composition("point-ctmle", {"family": "point", "p": 10}, "PointTreatment",
                lambda: _c().ATE(), method="collaborative_tmle"),
    Composition("point-drtmle", {"family": "point", "p": 10}, "PointTreatment",
                lambda: _c().ATE(), method=_drtmle),
    Composition("point-shift", {"family": "point", "p": 10, "treatment": "continuous"},
                "PointTreatment", _shift),
    Composition("longitudinal-ltmle", {"family": "longitudinal", "p": 10, "categorical": "codes", "nodes": 3, "time_varying": 2},
                "LongitudinalTreatment", _regimes,
                roles=("outcome_regression", "treatment_learner", "censoring_learner"),
                overrides={"cross_fit": False}),
    Composition("longitudinal-sdr", {"family": "longitudinal", "p": 10, "categorical": "codes", "nodes": 3, "time_varying": 2},
                "LongitudinalTreatment", _regimes, method="sdr",
                roles=("outcome_learner", "treatment_learner", "censoring_learner", "pseudo_learner"),
                overrides={"n_folds": 2}),
    Composition("discrete-survival", {"family": "discrete_survival", "p": 10, "categorical": "codes", "intervals": 10},
                "TimeToEvent", _surv_regimes,
                roles=("outcome_learner", "treatment_learner", "pseudo_learner"),
                overrides={"cross_fit": False}, design_extra={"grid": tuple(range(1, 11))}),
    Composition("mediation-interventional", {"family": "mediation", "p": 10}, "MediatedTreatment",
                lambda: _c().InterventionalMediation(),
                roles=("outcome_learner", "treatment_learner", "intermediate_learner", "pseudo_learner"),
                binary_outcome=False, dynamic_overrides=_observed_range),
)


def by_name(names: list[str] | None) -> list[Composition]:
    if not names:
        return list(COMPOSITIONS)
    table = {c.name: c for c in COMPOSITIONS}
    return [table[n] for n in names]


def learners_for(comp: Composition, learners: dict[str, Any]) -> dict[str, Any]:
    """The ``estimate`` keywords of ``comp`` filled from a learner set."""
    from sklearn.base import clone

    out = {}
    for role in comp.roles:
        task = ROLE_TASKS[role]
        if task == "outcome":
            task = "classification" if comp.binary_outcome else "regression"
        learner = learners[task]
        key = "outcome_learner" if role == "outcome_regression" else role
        if key == "outcome_learner":
            learner = learners["outcome_classification" if task == "classification" else "outcome_regression"]
        elif key == "treatment_learner":
            learner = learners["treatment"]
        out[key] = None if learner is None else clone(learner)
    return out


def build(comp: Composition, n: int, seed: int = 0) -> tuple[Any, Any, Any]:
    """``(study, frame, truth)`` for ``comp``."""
    from harness import data

    frame, truth = data.make(**{"family": comp.data["family"],
                                **{k: v for k, v in comp.law(n, seed).items() if k != "family"}})
    cleverly = _c()
    design = getattr(cleverly, comp.design)(**{**truth.design, **comp.design_extra})
    return cleverly.CausalStudy(frame, design=design), frame, truth


def fit(comp: Composition, learners: dict[str, Any], n: int = 1500, seed: int = 0,
        built: tuple[Any, Any, Any] | None = None) -> Any:
    study, frame, _ = built if built is not None else build(comp, n, seed)
    extra = comp.dynamic_overrides(frame) if comp.dynamic_overrides else {}
    method = comp.method(learners) if callable(comp.method) else comp.method
    return study.identify(comp.estimand()).estimate(
        method=method, random_state=seed, **learners_for(comp, learners), **comp.overrides,
        **extra)
