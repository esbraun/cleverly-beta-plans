r"""The S-mono law of the hazard survival studies, fixed by a deterministic rule (X14 F1).

S-mono is the S1 law of :mod:`tests.studies.point_survival_common` with the all-cause hazard
at node 3 multiplied by :math:`\kappa`.  A small :math:`\kappa` makes the arm-1 risk curve
nearly flat between horizons 2 and 3, so a per-horizon estimator's curve decreases there in a
known share of samples.  The rule fixes :math:`\kappa` before any study runs:

1. The declared learners come first.  The hazard, outcome and pseudo-outcome learners are
   :class:`WithoutW2`, a quasibinomial GLM with main terms in :math:`A` and :math:`W_1`.  The
   treatment and censoring learners are correct cell fits.
2. For a candidate :math:`\kappa`, :func:`limit_influence` computes the influence curve of the
   ``"iterated_mean"`` LTMLE at the population limits of those learners, by an exact sum over
   the finite support.  Then :math:`\sigma_\Delta = \operatorname{sd}(D_3 - D_2)` for arm 1,
   and :math:`p(\kappa) = \Phi(-\Delta(\kappa)\sqrt n / \sigma_\Delta(\kappa))` at
   :data:`DESIGN_N`, with :math:`\Delta = \psi_3 - \psi_2`.
3. :math:`\kappa` is the bisection root of :math:`p(\kappa) =` :data:`TARGET_SHARE` on
   :math:`(0, 1]`.

The limit fit at node :math:`k` is the weighted mean of the pseudo-outcome within each
:math:`W_1` cell of the followers at risk, which is what a main-terms GLM converges to when the
followers share one arm.  The fluctuation is the loss-weighted intercept of
``ltmle::UpdateQ``, solved at the population level.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, replace
from typing import Any

import numpy as np
from scipy.optimize import brentq
from scipy.special import expit, logit
from scipy.stats import norm
from sklearn.base import BaseEstimator

from cleverly.datasets import survival_point as law_module
from tests.studies.fractional_glm import QuasiBinomialGLM
from tests.studies.point_survival_common import SURVIVAL, Scenario, _hazard, _retained

#: The sample size the violation share is computed at.
DESIGN_N = 2000

#: The window of the violation share, and the root the rule solves for.
SHARE_WINDOW = (0.20, 0.35)
TARGET_SHARE = 0.275

#: The fewest expected observed events of each arm at node 3, at :data:`DESIGN_N`.
MIN_EVENTS = 15.0

#: The node the knob scales, and the horizons the violation is read between.
NODE = 3
PAIR = (2, 3)

#: The eight equally likely baseline strata ``(W1, W2)``.
STRATA = tuple((w1, w2) for w1 in (0, 1) for w2 in (0, 1, 2, 3))


class WithoutW2(BaseEstimator):
    """:class:`QuasiBinomialGLM` on each design without its ``W2`` column.

    Every hazard and outcome design of the S1 law starts ``[W1, W2, ...]``
    (:meth:`~cleverly.longitudinal.LongitudinalData.covariate_history` and the hazard
    history design), so dropping column 1 leaves main terms in ``W1`` and, on a hazard
    design, ``A``.  The solver is IRLS and draws no random number.
    """

    def _select(self, design: Any) -> np.ndarray:
        return np.delete(np.asarray(design, dtype=float), 1, axis=1)

    def fit(self, design: Any, target: Any, sample_weight: Any = None) -> WithoutW2:
        self.model_ = QuasiBinomialGLM().fit(
            self._select(design), target, sample_weight=sample_weight
        )
        self.classes_ = np.array([0.0, 1.0])
        return self

    def predict(self, design: Any) -> np.ndarray:
        return np.asarray(self.model_.predict(self._select(design)), dtype=float)

    def predict_proba(self, design: Any) -> np.ndarray:
        probability = self.predict(design)
        return np.column_stack([1.0 - probability, probability])


def smono(kappa: float) -> Scenario:
    """The S1 scenario with the node-3 hazard multiplied by ``kappa``."""
    return replace(SURVIVAL, name="s_mono", hazard_scale=((NODE, float(kappa)),))


@dataclass(frozen=True)
class Atom:
    """One point of the support: a stratum, an arm, and how follow-up ended."""

    probability: float
    stratum: tuple[int, int]
    arm: int
    last: int
    outcome: str  # "censored" at node ``last``, "event" at ``last``, or "survived"

    def at_risk(self, node: int) -> bool:
        """Whether the unit is uncensored through ``node`` and event-free before it."""
        if self.outcome == "censored":
            return node < self.last
        return node <= self.last


def atoms(scenario: Scenario) -> tuple[Atom, ...]:
    """Every point of the support of a binary-arm, one-cause scenario without ``L``."""
    out = []
    for stratum in STRATA:
        g = law_module.treatment_probabilities(*stratum, arms=scenario.arms)[0]
        for arm in scenario.levels:
            mass = g[arm] / len(STRATA)
            for node in range(1, scenario.n_times + 1):
                c = _retained(scenario, node, arm, *stratum, 0)
                h = _hazard(scenario, node, arm, *stratum, 0)
                out.append(Atom(mass * (1.0 - c), stratum, arm, node, "censored"))
                out.append(Atom(mass * c * h, stratum, arm, node, "event"))
                mass *= c * (1.0 - h)
            out.append(Atom(mass, stratum, arm, scenario.n_times, "survived"))
    return tuple(atom for atom in out if atom.probability > 0.0)


@dataclass(frozen=True)
class LimitFit:
    """The targeted limit of one arm's ``"iterated_mean"`` fit at one horizon."""

    psi: float
    targeted: dict[int, dict[tuple[int, int], float]]
    curve: np.ndarray


def limit_influence(scenario: Scenario, arm: int, horizon: int) -> LimitFit:
    """The limit fit and its influence curve over :func:`atoms`, for the declared learners."""
    support = atoms(scenario)
    g = {s: law_module.treatment_probabilities(*s, arms=scenario.arms)[0][arm] for s in STRATA}
    retained = {
        (k, s): _retained(scenario, k, arm, *s, 0)
        for k in range(1, horizon + 1)
        for s in STRATA
    }
    hazard = {
        (k, s): _hazard(scenario, k, arm, *s, 0) for k in range(1, horizon + 1) for s in STRATA
    }
    clever: dict[tuple[int, tuple[int, int]], float] = {}
    for s in STRATA:
        cumulative = g[s]
        for k in range(1, horizon + 1):
            cumulative *= retained[(k, s)]
            clever[(k, s)] = 1.0 / cumulative
    targeted: dict[int, dict[tuple[int, int], float]] = {horizon + 1: dict.fromkeys(STRATA, 0.0)}
    for k in range(horizon, 0, -1):
        mass = {}
        for s in STRATA:
            reach = g[s] / len(STRATA)
            for j in range(1, k):
                reach *= retained[(j, s)] * (1.0 - hazard[(j, s)])
            mass[s] = reach * retained[(k, s)]
        expected = {s: hazard[(k, s)] + (1.0 - hazard[(k, s)]) * targeted[k + 1][s] for s in STRATA}
        initial = {}
        for w1 in (0, 1):
            cell = [s for s in STRATA if s[0] == w1]
            total = sum(mass[s] for s in cell)
            mean = sum(mass[s] * expected[s] for s in cell) / total
            initial.update(dict.fromkeys(cell, mean))

        def score(epsilon: float, k: int = k, mass: Any = mass, expected: Any = expected,
                  initial: Any = initial) -> float:
            return sum(
                mass[s] * clever[(k, s)] * (expected[s] - expit(logit(initial[s]) + epsilon))
                for s in STRATA
            )

        epsilon = brentq(score, -30.0, 30.0, xtol=1e-14, rtol=1e-14)
        targeted[k] = {s: float(expit(logit(initial[s]) + epsilon)) for s in STRATA}
    psi = sum(targeted[1][s] for s in STRATA) / len(STRATA)
    curve = np.empty(len(support))
    for index, atom in enumerate(support):
        value = targeted[1][atom.stratum] - psi
        if atom.arm == arm:
            for k in range(1, horizon + 1):
                if not atom.at_risk(k):
                    break
                if atom.outcome == "event" and atom.last == k:
                    z = 1.0
                else:
                    z = targeted[k + 1][atom.stratum]
                value += clever[(k, atom.stratum)] * (z - targeted[k][atom.stratum])
        curve[index] = value
    return LimitFit(psi, targeted, curve)


def violation_share(kappa: float, *, arm: int = 1, n: int = DESIGN_N) -> tuple[float, float, float]:
    r"""``(p, Delta, sigma_Delta)`` of S-mono at ``kappa``, from the limit influence curves."""
    scenario = smono(kappa)
    probability = np.array([atom.probability for atom in atoms(scenario)])
    early, late = (limit_influence(scenario, arm, t) for t in PAIR)
    difference = late.curve - early.curve
    mean = float(probability @ difference)
    if abs(mean) > 1e-10:  # pragma: no cover - guards the enumeration
        raise AssertionError(f"the limit influence curve has mean {mean}, not zero")
    sigma = math.sqrt(float(probability @ difference**2))
    delta = late.psi - early.psi
    return float(norm.cdf(-delta * math.sqrt(n) / sigma)), delta, sigma


def expected_events(kappa: float, arm: int, *, node: int = NODE, n: int = DESIGN_N) -> float:
    """The expected observed events of ``arm`` at ``node`` in a sample of ``n``."""
    return n * sum(
        atom.probability
        for atom in atoms(smono(kappa))
        if atom.arm == arm and atom.outcome == "event" and atom.last == node
    )


def solve_kappa(tol: float = 1e-10) -> float:
    """The bisection root of ``violation_share(kappa) = TARGET_SHARE`` on ``(0, 1]``."""
    low, high = 1e-6, 1.0
    if not violation_share(high)[0] < TARGET_SHARE < violation_share(low)[0]:
        raise AssertionError("the violation share does not cross the target on (0, 1]")
    while high - low > tol:
        middle = 0.5 * (low + high)
        if violation_share(middle)[0] > TARGET_SHARE:
            low = middle
        else:
            high = middle
    return 0.5 * (low + high)

