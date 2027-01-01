"""Exact propagation of a hidden movement through PAF = 1 - B/O.
ratio_variance mirrors observed_variance; for a fraction it adds the exact ratio movement."""

import os
import numpy as np

RULE = os.environ.get("RULE", "ratio")
EXACT_ONLY = RULE == "exact"
from scipy.special import expit, logit
from cleverly.inference import _hidden as H
from cleverly.inference.delta import reference_quantile


def cuts(order, y, alpha, value):
    """Every qualifying prefix: (index order, end positions, observed value or nan, q)."""
    idx = np.argsort(-order, kind="stable")
    c = order[idx]
    yy = y[idx]
    seen = np.isfinite(yy)
    m = np.cumsum(seen)
    lo = np.minimum.accumulate(np.where(seen, yy, np.inf))
    hi = np.maximum.accumulate(np.where(seen, yy, -np.inf))
    with np.errstate(invalid="ignore"):
        dis = np.abs(np.diff(c)) > 1e-9 * np.maximum(abs(c[1:]), abs(c[:-1]))
    end = np.r_[dis | (np.isfinite(c[1:]) != np.isfinite(c[:-1])), True]
    hid = lo == hi if value is None else (lo == value) & (hi == value)
    k = np.flatnonzero(end & ((m == 0) | hid))
    v = np.where(m[k] > 0, lo[k], np.nan)
    q = np.array([H.hazard_bound(int(i), alpha) if i else 1.0 for i in m[k]])
    return idx, k, v, q


def ratio_reach(order, y, alpha, value, wb, wo, pi, t, B, O):
    """Largest |B'/O' - B/O| over cuts; wb, wo are the normalised masses in B and in O."""
    idx, k, v, q = cuts(order, y, alpha, value)
    if not k.size:
        return 0.0
    cum = lambda x: np.cumsum(x[idx])[k]
    out = 0.0
    for up in (True, False):  # risks above (seen 0) or below (seen 1) the seen value
        ok = np.isnan(v) | (v == (0 if up else 1))
        if not ok.any():
            continue
        ch = expit(logit(q) + (t if up else -t))
        s = 1.0 if up else -1.0
        dB = s * (q * cum(wb * pi) + ch * cum(wb * (1 - pi)))
        dO = s * (q * cum(wo * pi) + ch * cum(wo * (1 - pi)))
        B1 = np.clip(B + dB, 1e-12, 1)
        O1 = O + dO
        r = np.where(O1 > 0, B1 / np.maximum(O1, 1e-12), np.inf)
        r = np.where(np.isfinite(r), abs(r - B / O), 0.0)  # no finite bound: this cut adds nothing here
        out = max(out, float(np.max(r[ok])))
    return out


def ratio_variance(arm, natural, alpha, slopes):
    lin, ex = H_ORIG(arm, natural, alpha, slopes)
    frac = tuple(slopes) != (-1.0, 1.0)
    if natural.tilt is None or (not frac and not EXACT_ONLY):
        return ex, ex
    O = -1 / slopes[0]
    B = slopes[1] * O * O
    p = arm.population
    node = p.nodes[0]
    pi = natural.response
    g = natural.chances[0]
    pred = arm.predictions[0]
    tot = p.weights.sum()
    z = reference_quantile(alpha)
    add = 0.0
    for a in range(g.shape[1]):
        on = slopes[0] * arm.chances[0][:, a]
        base = p.weights * abs(on + slopes[1] * g[:, a])
        use = base > 0
        if not use.any():
            continue
        k = natural.kappa[:, a]
        mass = base * k
        left = p.weights * k * on / node.bounded[:, a]
        right = p.weights * k * slopes[1] / pi[:, a]
        f = (node.taken == a) & np.isfinite(p.outcome)
        y = np.where(f, p.outcome, np.nan)[use]
        credit = (
            np.sum(np.where(f, left * arm.residuals[0] + right * natural.residuals[0], 0.0) ** 2) / tot**2
        )
        with np.errstate(divide="ignore"):
            raw = mass / np.where(g[:, a] > 0, node.raw[:, a], 1.0)
        T = 0.0
        for order, value in (
            (abs(left + right), None),
            (raw, None),
            (-pred[:, a], 0),
            (pred[:, a], 1),
        ):
            T = max(
                T,
                (0.0 if EXACT_ONLY else H._reach(order[use], mass[use], y, alpha, value) / tot),
                0.0
                if (EXACT_ONLY and frac)
                else H._reach(
                    order[use],
                    mass[use],
                    y,
                    alpha,
                    value,
                    exact=(base[use], pi[use, a], float(natural.tilt[a])),
                )
                / tot,
                0.0
                if not frac
                else ratio_reach(
                    order[use],
                    y,
                    alpha,
                    value,
                    (p.weights * arm.chances[0][:, a])[use] / tot,
                    (p.weights * g[:, a])[use] / tot,
                    pi[use, a],
                    float(natural.tilt[a]),
                    B,
                    O,
                ),
            )
        add += max(0.0, (T / z) ** 2 - credit)
    return add, add


H_ORIG = H.observed_variance


def candidate(arm, natural, alpha, slopes):
    if RULE == "plan":
        return (H_ORIG(arm, natural, alpha, slopes)[1],) * 2
    return ratio_variance(arm, natural, alpha, slopes)
