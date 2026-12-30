"""Prototype of the rule of plan rev 1, read off a finished iterated-mean fit. Changes nothing.

A constant level is a treatment level, at the last decision before a fit's horizon, whose scored rows hold
one outcome value.  For a yes/no outcome its rows' residuals have a variance of at most 1/4 whatever
the risks are, so an estimate with gradient g over the fits may miss at most
``V_c = n**-2 sum_u (sum_{i in u} |sum_r g_r eta_ir| / 2)**2``.
"""

import numpy as np

EPS = np.finfo(float).eps


def outcome(data, fit):
    if data.is_survival:
        return np.asarray(data.event_by(fit.horizon, fit.cause), float)
    return np.asarray(data.outcome_at(fit.horizon), float)


def node(data, fit):
    """Scored rows, their coefficients, and the constant levels as (level, rows, units)."""
    y = outcome(data, fit)
    if fit.hazard_clever is not None:
        clever, trained = np.asarray(fit.hazard_clever, float)[:, fit.horizon - 1], np.ones(data.n, bool)
        # The rows at risk at the horizon: no event before it.
        if fit.horizon > 1:
            trained = np.asarray(data.event_by(fit.horizon - 1), float) == 0
    else:
        step = next(s for s in fit.steps if s.time == fit.horizon)
        clever, trained = np.asarray(step.clever, float), np.asarray(step.trained_on, bool)
    eta = np.asarray(data.weights, float) * clever
    rows = trained & (eta != 0) & np.isfinite(y)
    eta = np.where(rows, eta, 0.0)
    a = np.asarray(data.treatment, float)[:, 0 if data.treatment_held else fit.horizon - 1]
    tol = 8 * EPS * np.nanmax(np.abs(y))
    units = np.arange(data.n) if data.cluster is None else np.asarray(data.cluster)
    flat = []
    for level in np.unique(a[rows]):
        at = rows & (a == level)
        if np.ptp(y[at]) <= tol:
            flat.append((float(level), at, np.unique(units[at]).size))
    whole = len(np.unique(a[rows])) == len(flat) and np.ptp(y[rows]) <= tol
    return rows, eta, flat, whole, units


def share(data, parts, variance):
    """``parts`` holds (fit, gradient) pairs.  Returns the ceiling share and the constant levels."""
    blocks, seen = {}, []
    for fit, g in parts:
        rows, eta, flat, whole, units = node(data, fit)
        key = (fit.horizon, fit.cause)
        hidden, total = blocks.setdefault(key, [np.zeros(data.n, bool), np.zeros(data.n)])
        total += g * eta
        if g and not whole:
            for level, at, m in flat:
                hidden |= at
                seen.append((level, m))
    _, code = np.unique(units, return_inverse=True)
    if data.cluster is None:
        v = sum(np.sum(np.where(h, t, 0.0) ** 2) for h, t in blocks.values()) / 4
    else:
        load = sum(np.where(h, np.abs(t), 0.0) for h, t in blocks.values())
        v = np.sum(np.bincount(code, weights=load) ** 2) / 4
    v /= data.n**2
    return (v / (v + variance) if v > 0 else 0.0), seen


def report(result):
    """``name -> (share, levels)`` for the means and the default contrasts of a fit."""
    fits = {(f.regimen.label, f.cause, f.horizon): f for f in result.fits.values()}
    out = {}
    for name, (label, cause, horizon) in result.parameter_index.items():
        two = label.split(" vs ")
        parts = [(fits[(two[0], cause, horizon)], 1.0)]
        if len(two) == 2:
            parts.append((fits[(two[1], cause, horizon)], -1.0))
        out[name] = share(result.data, parts, float(result.estimates[name].plugin_std_error) ** 2)
    return out
