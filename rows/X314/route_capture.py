"""Capture one authorized X314 route availability key in an isolated worker.

Importing this module loads no study or estimator. The driver checks package
roots and versions. No raw records, pathnames or free-form messages leave
the worker. Hash warning text in order and preserve repetitions.
"""

import hashlib
import json
import math
import re
import warnings
from dataclasses import asdict
from functools import wraps
from unittest.mock import patch


KINDS = (
    "mar",
    "multimar",
    "comp:binary_observational_mar",
    "comp:binary_mar_outcome_and_treatment",
    "canon:both_correct",
    "canon:outcome_correct",
    "canon:treatment_correct",
    "ord_g_only",
    "ord_Q_only",
)
_MEANS = ("ey0", "ey1", "ate")
_MULTI = ("ey[high]", "ey[low]", "ey[mid]") + tuple(
    f"{stem}[{arm} vs high]" for stem in ("ate", "rr", "or") for arm in ("low", "mid")
)
TARGETS = {
    "mar": _MEANS,
    "multimar": _MULTI,
    **{k: (*_MEANS, "rr", "or") for k in KINDS if k.startswith("comp:")},
    **{k: _MEANS for k in KINDS if k.startswith("canon:")},
    **{k: ("ate", "ey1") for k in KINDS if k.startswith("ord_")},
}
# The single-guard calls retain the package default (automatic band).
BANDS = frozenset(k for k in KINDS if k == "multimar" or k.startswith(("comp:", "ord_")))


def _digest(value):
    encoded = json.dumps(value, sort_keys=True, allow_nan=False, separators=(",", ":"))
    return hashlib.sha256(encoded.encode()).hexdigest()


def _array(values):
    """Include axes and dtype. Object arrays must never hash pointer bytes."""
    import numpy as np

    if values is None:
        return None
    a = np.asarray(values)
    body = _digest(a.tolist()) if a.dtype.hasobject else hashlib.sha256(a.tobytes()).hexdigest()
    return a.dtype.str, a.shape, body


def _input(frame):
    return _digest([_array(frame.index), [
        (name, str(frame[name].dtype), _array(frame[name])) for name in frame
    ]])


def _predictions(nuisance):
    def primary(q, g):
        return (
            _array(q.observed),
            [(float(key), _array(array)) for key, array in sorted(q.arms.items())],
            tuple(map(float, g.arms)),
            _array(g.values),
        )

    inner = nuisance.inner
    return _digest(dict(
        primary=primary(nuisance.outcome, nuisance.propensity),
        missingness=_array(nuisance.missingness),
        treatment_observation=_array(nuisance.treatment_observation),
        slabs=None if inner is None else [
            primary(q, g) for q, g in zip(inner.outcome, inner.propensity, strict=True)
        ],
    ))


def _configuration(model, config, seed):
    fields = (
        "estimands guard reduction reduced_crossfit max_outer update_order randomized "
        "cross_fit n_folds stratify_folds g_bounds nuisance_bound random_state "
        "simultaneous n_multiplier multiplier_kind band_scale band_reference"
    )
    resolved = (
        "family targeting_scheme cross_fit n_folds g_bounds g_bounds_conditional "
        "missingness_bound q_bounds screen_treatment estimands alpha_sig random_state"
    )
    roles = (
        "outcome treatment missingness reduced_outcome reduced_treatment "
        "reduced_mechanism_residual"
    )
    learners = {}
    for role in roles.split():
        learner = getattr(model, role + "_learner")
        # The registered law tables are checked through source and prediction
        # equality. Include learner class and scalar tuning choices here.
        learners[role] = (
            type(learner).__module__, type(learner).__qualname__,
            {k: getattr(learner, k) for k in ("C", "max_iter", "columns")
             if hasattr(learner, k)},
        )
    return _digest(dict(
        requested={k: getattr(model, k) for k in fields.split()},
        resolved={k: getattr(config, k) for k in resolved.split()},
        targeting=asdict(config.targeting_spec), seed=seed, learners=learners,
    ))


def _observe(record):
    """Read at the raw-law boundary, before targeting can withhold the fit."""
    from cleverly.estimators import DRTMLE

    original = DRTMLE._nuisances

    @wraps(original)
    def observed(model, data, folds, scaler, config, intermediate_value, seed=None):
        if record["fold_hash"] is not None:
            raise ValueError("unexpected additional nuisance draw")
        record["fold_hash"] = _digest([folds.n_folds, _array(folds.assignment)])
        record["config_hash"] = _configuration(model, config, seed)
        result = original(model, data, folds, scaler, config, intermediate_value, seed=seed)
        record["prediction_hash"] = _predictions(result[0])
        return result

    return patch.object(DRTMLE, "_nuisances", observed)


def _ordinary(kind, i):
    import numpy as np
    import pandas as pd
    from cleverly.estimators import DRTMLE
    from scipy.special import expit
    from sklearn.linear_model import LinearRegression, LogisticRegression

    g = np.random.default_rng(970000 + i)
    w = g.standard_normal((2000, 3))
    a = g.binomial(1, expit(w @ [0.8, 0.4, -0.4]))
    y = g.binomial(1, expit(-0.3 + 0.5 * a + w @ [0.6, -0.4, 0.3])).astype(float)
    cols = ["w1", "w2", "w3"]
    frame = pd.DataFrame(w, columns=cols).assign(A=a, Y=y)
    model = DRTMLE(
        estimands=("ate", "ey1"),
        cross_fit=True,
        random_state=980000 + i,
        outcome_learner=LogisticRegression(C=1e4, max_iter=1000),
        treatment_learner=LogisticRegression(C=1e4, max_iter=1000),
        reduced_outcome_learner=LinearRegression(),
        reduced_mechanism_residual_learner=LinearRegression(),
        guard=("g",) if kind == "ord_g_only" else ("Q",),
    )
    # route_probe supplies no truth table here. Fingerprint the outcome
    # law itself, without introducing a numerical truth approximation.
    law = dict(w="iid_standard_normal_3", logit_y=[-0.3, 0.5, 0.6, -0.4, 0.3])
    return frame, law, lambda: model.fit(
        frame, treatment="A", outcome="Y", covariates=cols
    ).single()


def _draw(kind, i):
    if kind.startswith("ord_"):
        return _ordinary(kind, i)
    if kind == "mar":
        from tests.studies import canonical_mar_drtmle as study
    elif kind == "multimar":
        from tests.studies import canonical_multi_arm_mar_drtmle as study
    elif kind.startswith("comp:"):
        from tests.studies import canonical_composite_drtmle as study
    else:
        from tests.studies import canonical_drtmle as study

    if ":" in kind:
        scenario = kind.split(":")[1]
    elif hasattr(study, "SCENARIO"):
        scenario = study.SCENARIO
    else:
        scenario = next(iter(study.STUDY.scenarios))
    n = 3000 if kind.startswith("canon:") else study.STUDY.n
    frame, truths = study.draw_scenario(scenario, n, i)
    args = ()
    if kind.startswith("comp:"):
        # The registration's separate guard=() tmle_ate comparator is not
        # an output of the DR fit in route_probe.
        args = (study.LAWS[scenario],)
    elif kind.startswith("canon:"):
        args = (scenario,)
    return frame, truths, lambda: study.fit_cleverly(frame, *args)


def _number(value):
    if value is None:
        return None
    x = float(value)
    return x if math.isfinite(x) else None


def _interval(pair):
    if pair is None:
        return None
    low, high = map(_number, pair)
    return [low, high] if low is not None and high is not None else None


def _family_omission(result, members):
    """Read TMLE._with_simultaneous's checks in order for these singleton draws."""
    from cleverly.estimators.tmle import (
        constant_arm_members,
        has_t_reference,
        known_regime_estimates,
        out_of_range,
        supplies_inference,
    )

    if result.estimator.simultaneous is False:
        return "disabled"
    if result.simultaneous is not None:
        # A family was built. A missing eligible member has no family excuse.
        return "unexplained"
    if constant_arm_members(result.estimates):
        return "constant_arm"
    if len(members) < 2:
        return "too_few_members"
    if not supplies_inference(result.inference_status):
        return "fit_inference"
    if has_t_reference(members):
        return "t_reference"
    if known_regime_estimates(members):
        return "known_regime"
    if out_of_range(members, result.estimator.band_scale):
        return "out_of_range"
    if any(est.jackknife is not None for est in members.values()):
        return "jackknife"
    return "unexplained"


def _target(estimate, band, name, member, family):
    eligible = bool(estimate.supplies_inference)
    # Keep an actual member with nonfinite limits distinguishable from
    # an omission. Its name and support survive even when limits are null.
    present = band is not None and name in band.bands
    omission = None if present else family
    if not present and family != "disabled" and not member:
        omission = "node" if estimate.node is not None else "withheld"
    return dict(
        psi=_number(estimate.psi),
        se=_number(estimate.std_error) if eligible else None,
        ci=_interval(estimate.ci) if eligible else None,
        band=_interval(band.bands[name]) if present else None,
        status=str(estimate.inference),
        support=str(estimate.support.label),
        supplies_inference=eligible,
        band_support=str(band.support.label) if present else None,
        band_member=member,
        band_omission=omission,
    )


def _outputs(result):
    from cleverly.inference.multiplier import band_member

    repeat, = result.repeats
    members = {name: est for name, est in result.estimates.items() if band_member(est)}
    family = _family_omission(result, members)
    band = result.simultaneous
    exits = []
    for name, fluctuation in repeat.fluctuations.items():
        reduction = fluctuation.reduction
        exits.append(dict(name=name, exit=str(reduction.exit_reason), conv=bool(reduction.converged)))
    return dict(
        band_names=[] if band is None else sorted(band.bands),
        targets={name: _target(est, band, name, name in members, family)
                 for name, est in result.estimates.items()},
        exits=exits,
        scores=[
            dict(name=row.name, kind=row.kind, score=_number(row.score),
                 threshold=_number(row.threshold), failure=bool(row.failure))
            for row in result.diagnostics.score_equations().rows
        ],
    )


def _message(category, message):
    return dict(category=category.__name__, message_hash=_digest(str(message)))


def _error(exc):
    record = getattr(exc, "record", None)
    detail = record.detail if record is not None else {}

    def label(value):
        if value is None:
            return None
        text = str(value)
        return text if re.fullmatch(r"[A-Za-z0-9_() .:-]{1,96}", text) else _digest(text)

    def diagnostic(value):
        if isinstance(value, (tuple, list)):
            return [_number(x) for x in value]
        return _number(value)

    return dict(
        **_message(type(exc), exc),
        reason=label(record.reason if record is not None else exc.refusal.reason),
        step=label(detail.get("step", getattr(record, "stage", None))),
        component=label(getattr(record, "component", None)),
        equation=label(getattr(record, "equation", None)),
        scale=diagnostic(detail.get("scale", detail.get("score_scale"))),
        score=diagnostic(detail.get("score", detail.get("solver_score"))),
    )


def capture(kind, i):
    """One full fit. Unexpected errors propagate to stop the driver."""
    if kind not in KINDS or type(i) is not int or not 0 <= i < 40:
        raise ValueError("unknown route key")
    record = dict(sc=kind, i=i, fold_hash=None, prediction_hash=None,
                  config_hash=None, error=None, targets={}, band_names=[], exits=[], scores=[])
    with warnings.catch_warnings(record=True) as seen:
        warnings.simplefilter("always")
        import cleverly

        frame, truth, fit = _draw(kind, i)
        record.update(input_hash=_input(frame), truth_hash=_digest(truth))
        with _observe(record):
            try:
                result = fit()
            except cleverly.CleverlyError as exc:
                record["error"] = _error(exc)
            else:
                record.update(_outputs(result))
    record["warnings"] = [_message(w.category, w.message) for w in seen]
    return record
