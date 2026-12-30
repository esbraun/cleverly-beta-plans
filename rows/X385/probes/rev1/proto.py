"""Prototype of plan rev 1, installed over cleverly-tmle 3447345d by monkeypatch.

``constant_levels(data, fit)`` gives the treatment levels, at any decision up to the horizon, whose scored
rows hold one outcome value.  Any such level gives the mean
``constant_node_plugin``, and so does a contrast or a coefficient that reads the mean."""
import numpy as np
import cleverly.longitudinal.estimator as E
from cleverly._inference_status import CONSTANT_NODE_STATUS, precedent_status
from dataclasses import replace

EPS = np.finfo(float).eps
NOW = []


def constant_levels(data, fit, last_only=False):
    """``(decision, level)`` of each constant level among the scored rows at the horizon."""
    y = np.asarray(data.event_by(fit.horizon, fit.cause) if data.is_survival else data.outcome_at(fit.horizon), float)
    w = np.asarray(data.weights, float)
    if fit.hazard_clever is not None:
        rows = np.asarray(fit.hazard_clever)[:, fit.horizon - 1] != 0
        if fit.horizon > 1:
            rows = rows & (np.asarray(data.event_by(fit.horizon - 1), float) == 0)
    else:
        step = next((s for s in fit.steps if s.time == fit.horizon), None)
        if step is None:
            return ()
        rows = np.asarray(step.trained_on, bool) & (np.asarray(step.clever) != 0)
    rows = rows & (w > 0) & np.isfinite(y)
    if not rows.any():
        return ()
    tol = 8 * EPS * np.nanmax(np.abs(y[w > 0]))
    out = []
    last = 1 if data.treatment_held else fit.horizon
    for time in range(last if last_only else 1, last + 1):
        if data.node_kind(time) != "categorical":
            continue
        a = np.asarray(data.treatment, float)[:, time - 1]
        out += [(time, float(v)) for v in np.unique(a[rows]) if np.ptp(y[rows & (a == v)]) <= tol]
    return tuple(out)


def install():
    status = E._parameter_status

    def judged(inference, *read, supplemented=False):
        got = status(inference, *read, supplemented=supplemented)
        for f in read:
            flat = constant_levels(NOW[-1], f)
            # A whole node of a yes/no outcome keeps the shipped rule.
            if flat and not (E.constant_nodes(f) and supplemented):
                return precedent_status((got, CONSTANT_NODE_STATUS))
        return got

    E._parameter_status = judged
    for name in ("_estimates", "_policy_estimates", "_msm_estimates"):
        def wrap(data, *a, _old=getattr(E, name), _msm=name == "_msm_estimates", **k):
            NOW.append(data)
            try:
                out = _old(data, *a, **k)
            finally:
                NOW.pop()
            if _msm:
                for m in a[0]:
                    if any(constant_levels(data, f) for f in m.fits):
                        for key, e in out.estimates.items():
                            out.estimates[key] = replace(e, inference=precedent_status((e.inference, CONSTANT_NODE_STATUS)))
            return out
        setattr(E, name, wrap)
