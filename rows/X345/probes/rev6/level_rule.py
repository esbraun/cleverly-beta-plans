"""Prototype of the level rule of plan rev 6: what a constant level of the last node may hide.

``install()`` records, for each finished longitudinal estimate, the missing share of its variance.
Nothing in a result changes.
"""

import cleverly.longitudinal.estimator as E
import numpy as np

EPS = np.finfo(float).eps
LOG = []


def outcome(data, fit):
    if data.is_survival:
        return np.asarray(data.event_by(fit.horizon, fit.cause), float)
    return np.asarray(data.outcome_at(fit.horizon), float)


def read(data, fit):
    """The node's rows, levels, loadings and the constant levels of one fit."""
    step = next(s for s in fit.steps if s.time == fit.horizon)
    w = np.asarray(data.weights, float)
    eta = w * np.asarray(step.clever, float)
    y = outcome(data, fit)
    rows = np.asarray(step.trained_on, bool) & (eta != 0) & np.isfinite(y)
    a = np.asarray(data.treatment, float)[:, fit.horizon - 1]
    tol = 8 * EPS * np.nanmax(np.abs(y))
    units = np.arange(data.n) if data.cluster is None else np.asarray(data.cluster)
    flat = []
    for level in np.unique(a[rows]):
        at = rows & (a == level)
        if np.ptp(y[at]) <= tol:
            m = np.unique(units[at]).size
            value = y[at][0]
            same = np.unique(units[rows & (np.abs(y - value) <= tol)]).size
            known = m >= 3 or (same > 1 and same >= 0.05 * np.unique(units[rows]).size)
            flat.append((level, at, m, value, known))
    return rows, a, eta, y, flat, units


def missing(data, fit, scale, sizing):
    """Per row the standard deviation that a constant level may hide, times its loading."""
    rows, a, eta, y, flat, units = read(data, fit)
    sd = np.zeros(data.n)
    kept = [f for f in flat if f[4]]
    if not kept or np.unique(a[rows]).size == 1:
        return sd, eta, kept, units
    vary = rows.copy()
    for _, at, *_ in kept:
        vary &= ~at
    if not vary.any():
        return np.where(rows, np.inf, 0.0), eta, kept, units
    step = next(s for s in fit.steps if s.time == fit.horizon)
    r = np.asarray(step.pseudo_outcome - step.targeted, float) * scale
    node = np.mean(r[vary] ** 2)
    for _, at, m, value, _ in kept:
        away = np.mean((y[rows & (np.abs(y - value) > 0)] - value) ** 2)
        three = 3.0 / m * away
        cost = data.family != "binomial"
        v = min(node, three) if sizing == "three" or not cost else node
        sd[at] = np.sqrt(v)
    return sd, eta, kept, units


def shares(data, estimates, contributors, scaler, sizing="rev6"):
    scale = float(scaler.range)
    parts = {}
    out = {}
    for name, fits in contributors.items():
        eta = np.zeros(data.n)
        sd = np.zeros(data.n)
        info = []
        for fit, sign in zip(fits, (1.0, -1.0)):
            if id(fit) not in parts:
                parts[id(fit)] = missing(data, fit, scale, sizing)
            s, e, kept, units = parts[id(fit)]
            eta += sign * np.where(s > 0, e, 0.0)
            sd = np.maximum(sd, s)
            info += [(float(k[0]), k[2], float(k[3])) for k in kept]
        if not info or not sd.any():
            continue
        load = np.where(eta != 0, sd, 0.0) * np.abs(eta)
        _, code = np.unique(units, return_inverse=True)
        v = np.sum(np.bincount(code, weights=load) ** 2) / data.n**2
        own = float(np.asarray(estimates[name].variance))
        out[name] = (v / (v + own) if np.isfinite(v) else 1.0, v, own, info)
    return out


def install():
    old = E._judge_unseen_means

    def judge(data, estimates, contributors, support_of, scaler):
        done = old(data, estimates, contributors, support_of, scaler)
        LOG.append(
            {s: shares(data, done, contributors, scaler, s) for s in ("rev6", "three")}
        )
        return done

    E._judge_unseen_means = judge


def decide(data, estimates, contributors, scaler, reach, alpha=0.05):
    """The rule of section 2.2a: ``name -> (decision, s1, s2, widened standard error ratio)``."""
    from cleverly.inference.node_variance import hazard_bound

    scale = float(scaler.range)
    out, held = {}, {}
    for name, fits in contributors.items():
        eta, full, left, add = (np.zeros(data.n) for _ in range(4))
        seen = False
        for fit, sign in zip(fits, (1.0, -1.0)):
            if id(fit) not in held:
                held[id(fit)] = missing(data, fit, scale, "rev6")
            sd, e, kept, units = held[id(fit)]
            if not sd.any():
                continue
            seen = True
            step = next(s for s in fit.steps if s.time == fit.horizon)
            a = np.asarray(data.treatment, float)[:, fit.horizon - 1]
            on = np.asarray(step.trained_on, bool) & (e != 0)
            eta += sign * np.where(sd > 0, e, 0.0)
            full = np.maximum(full, sd)
            for level, _, m, _, _ in kept:
                at = on & (a == level)
                h = hazard_bound(m, alpha)
                if reach and h <= 0.5:
                    # The shipped rule adds the loadings of the levels with their signs.
                    add += sign * at * np.sqrt(h * (1 - h)) * np.abs(e)
                else:
                    left = np.maximum(left, np.where(at, sd, 0.0))
        if not seen:
            continue
        _, code = np.unique(units, return_inverse=True)

        def total(load):
            return float(np.sum(np.bincount(code, weights=load) ** 2)) / data.n**2

        own = float(np.asarray(estimates[name].variance))
        cost = data.family != "binomial"
        wide = own + total(add)
        v1, v2 = total(np.where(eta != 0, full, 0) * abs(eta)), total(np.where(eta != 0, left, 0) * abs(eta))
        s1 = v1 / (v1 + own) if np.isfinite(v1) else 1.0
        s2 = v2 / (v2 + wide) if np.isfinite(v2) else 1.0
        verdict = "withheld" if cost or s2 > 0.1 else "label" if s1 > 0.01 else "plain"
        out[name] = (verdict, s1, s2, float(np.sqrt(wide / own)) if own > 0 else np.inf)
    for name, fits in contributors.items():
        if len(fits) == 2:  # a contrast takes a withheld mean
            means = [out.get(n) for n, f in contributors.items() if len(f) == 1 and f[0] in fits]
            if any(x is not None and x[0] == "withheld" for x in means):
                out[name] = ("withheld", *(out.get(name, (0, 0, 0, 1.0))[1:]))
    return out
