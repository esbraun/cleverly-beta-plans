"""Prototype of plan rev 3, installed over cleverly-tmle 3447345d by monkeypatch.

``constant_levels(data, fit)`` gives the ``(visit, level)`` pairs, at any categorical visit up to the
horizon, whose scored rows hold one outcome value.  Against rev 2: a working-model coefficient reads only
the rows on which its own loading is nonzero.  Against rev 1: every visit of a plan that is not wholly
natural, the row coefficients of the stacked regression, no second check of a separable fit, and precedence
of a whole node at the horizon only."""
import numpy as np
from dataclasses import replace
import cleverly.longitudinal.baselines as B
import cleverly.longitudinal.estimator as E
from cleverly._inference_status import CONSTANT_NODE_STATUS, precedent_status
from cleverly.interventions import Incremental, ModifiedPolicy
from cleverly.interventions.policy import policy_moves_dose

EPS, ZERO = np.finfo(float).eps, 1e-10
NOW, LAST = [], {}


def _stacked(data, plan, nodes, psi, *, cause, _old=B.stacked_gcomp_curve):
    """The shipped curve.  Keeps the rows whose residual at the last regression has a nonzero coefficient."""
    kept = []
    solve = B._solve
    B._solve = lambda m, v: kept.append(solve(m, v)) or kept[-1]
    try:
        curve = _old(data, plan, nodes, psi, cause=cause)
    finally:
        B._solve = solve
    if len(kept) == len(nodes):
        node = nodes[-1]
        c = node.model.design_dot(B.outcome_design(data, plan, node.time), kept[-1])
        c = np.where(node.fitted_on, np.abs(c) * np.asarray(data.weights, float), 0.0)
        LAST[curve.tobytes()] = c > ZERO * c.max()
    return curve


B.stacked_gcomp_curve = _stacked


def natural(data, fit):
    """Whether the plan changes no treatment up to the horizon, by its maps on every level."""
    plan = getattr(fit.regimen, "plan", None)
    if plan is None:
        return False
    names = {k: np.asarray(v) for k, v in zip(data.baseline_names, np.asarray(data.baseline).T)}
    for time in range(1, (1 if data.treatment_held else fit.horizon) + 1):
        node = plan[time - 1]
        if isinstance(node, Incremental):
            d = node.delta
            same = len(set(d.values())) == 1 and len(d) > 1 if isinstance(d, dict) else d == 1.0
        elif isinstance(node, ModifiedPolicy) and data.node_kind(time) == "categorical":
            a = np.asarray(data.treatment, float)[:, time - 1]
            same = all(np.all(node.apply(np.full(data.n, v), names) == v) for v in np.unique(a[np.isfinite(a)]))
        elif callable(node) or not hasattr(node, "name"):
            return False
        else:
            same = not policy_moves_dose(node) and type(node).__name__ != "Stochastic"
        if not same:
            return False
    return True


def scored(data, fit):
    y = np.asarray(data.event_by(fit.horizon, fit.cause) if data.is_survival else data.outcome_at(fit.horizon), float)
    if fit.hazard_clever is not None:
        rows = np.asarray(fit.hazard_clever)[:, fit.horizon - 1] != 0
        if fit.horizon > 1:
            rows = rows & (np.asarray(data.event_by(fit.horizon - 1), float) == 0)
    else:
        step = next((s for s in fit.steps if s.time == fit.horizon), None)
        if step is None:
            return y, np.zeros(data.n, bool)
        last = LAST.get(np.asarray(fit.influence_curve_scaled).tobytes())
        rows = np.asarray(step.trained_on, bool) & (np.asarray(step.clever) != 0) if last is None else last
    return y, rows & (np.asarray(data.weights, float) > 0) & np.isfinite(y)


def constant_levels(data, fit, support=None):
    # The builder of a separable fit judges its own arms, one event each (``at_risk_levels`` is set).
    y, rows = scored(data, fit)
    if support is not None:
        rows = rows & support
    if fit.at_risk_levels or not rows.any() or natural(data, fit):
        return ()
    tol, out = 8 * EPS * np.abs(y[rows]).max(), []
    for time in range(1, (1 if data.treatment_held else fit.horizon) + 1):
        if data.node_kind(time) == "categorical":
            a = np.asarray(data.treatment, float)[:, time - 1]
            out += [(time, float(v)) for v in np.unique(a[rows]) if np.ptp(y[rows & (a == v)]) <= tol]
    return tuple(out)


def loadings(m):
    """``(n, cells, terms)``: which rows of each cell have a nonzero weight in each coefficient's curve."""
    load = np.abs(np.einsum("pq,ikq->ikp", np.linalg.inv(m.projection.jacobian), m.model.weighted_design))
    return load > ZERO * load.max(axis=(0, 1))


def coefficient_levels(data, m, column, support=None):
    """The constant levels that one coefficient reads, by regimen and horizon.

    A model with as many distinct design rows as terms is saturated: each coefficient is a sum of means of
    the groups that share a row, so each group is judged alone.  Else the rows of a nonzero loading are."""
    on = (loadings(m) if support is None else support)[:, :, column]
    n, cells, p = m.model.weighted_design.shape
    rows, group = np.unique(np.round(np.asarray(m.model.design).reshape(-1, p), 12), axis=0, return_inverse=True)
    group = group.reshape(n, cells) if len(rows) == p else np.zeros((n, cells), int)
    return [sum((constant_levels(data, f, on[:, k] & (group[:, k] == j)) for j in np.unique(group[:, k])), ())
            for k, f in enumerate(m.fits)]


def whole(data, fit):
    y, rows = scored(data, fit)
    return bool(rows.any()) and np.ptp(y[rows]) <= 8 * EPS * np.abs(y[rows]).max()


def install():
    status = E._parameter_status

    def judged(inference, *read, supplemented=False):
        got = status(inference, *read, supplemented=supplemented)
        for f in read:
            if constant_levels(NOW[-1], f) and not (supplemented and whole(NOW[-1], f)):
                return precedent_status((got, CONSTANT_NODE_STATUS))
        return got

    E._parameter_status = judged
    for name in ("_estimates", "_policy_estimates", "_msm_estimates"):
        def wrap(data, *a, _old=getattr(E, name), name=name, **k):
            NOW.append(data)
            try:
                out = _old(data, *a, **k)
            finally:
                NOW.pop()
            if name == "_msm_estimates":
                for m in a[0]:
                    on = loadings(m)
                    for column, term in enumerate(m.model.terms):
                        key = f"msm_regimen[{term}]" if m.cause is None else f"msm_regimen[{term}{E.CAUSE_INFIX}{m.cause}]"
                        if any(coefficient_levels(data, m, column, on)):
                            e = out.estimates[key]
                            out.estimates[key] = replace(e, inference=precedent_status((e.inference, CONSTANT_NODE_STATUS)))
            return out
        setattr(E, name, wrap)
