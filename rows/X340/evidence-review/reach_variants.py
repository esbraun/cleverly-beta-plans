"""The planned reach (rev 13) and four repairs, read from one fitted result.

plan    the reach of evidence/reopen/cap3.py: at a policy node the retention of the observed arm stands in for every arm
arm     the same mass with the retention predicted at each policy arm (one more prediction per arm from the fitted learner)
follow  the larger of that mass and the mass that the followers' own weights give, per visit (policy nodes with dropout only)
stop    no exemption (infinite reach) at a policy node with dropout, or when the upper bound clips a row at risk
"""
import numpy as np
from cleverly.inference.influence import influence_variance
from cleverly.longitudinal import sequential as Q

ARMS, _original = {}, Q._retention_factor


def _recording(data, plans, time, fit_at, **k):
    """The library's retention fit, asked for one more prediction per arm at the observed earlier history."""
    more = []
    for code in range(2 + int(np.nanmax(data.node_codes(time))) - 1):
        values = np.array(data.treatment, float); values[:, time - 1] = code
        more.append(type("Arm", (), dict(label=f"arm {code}", values=np.nan_to_num(values)))())
    out = _original(data, [*plans, *more], time, fit_at, **k)
    ARMS[time] = np.column_stack([out.by_plan.pop(a.label) for a in more]); return out


Q._retention_factor = _recording


def fit_reach(result, fit):
    data, (lo, hi), rep = result.data, result.config.g_bounds, result.repeats[0]
    W = np.asarray(data.weights, float); n = W.size
    before = np.ones(n, bool); omega = np.ones(n); prev = np.ones(n); pnum = np.ones(n)
    num = fit.cumulative_numerator; plan, arm, follow, size, upper, blind = [], [], [], [], False, False
    for s in sorted(fit.steps, key=lambda s: s.time):
        t = s.time - 1; raw = fit.cumulative_unbounded[:, t]; b = fit.cumulative[:, t]
        f = np.asarray(s.trained_on, bool); ok = before & np.isfinite(raw); nt = np.ones(n) if num is None else num[:, t]
        pol = fit.policy[t] if fit.policy else None
        if pol is None or fit.node_ratio is not None:
            miss = armed = np.where(ok, np.maximum(1 - raw / np.where(b > 0, b, 1), 0), 0)
            upper |= bool((raw[ok] > b[ok] + 1e-12).any())
            if fit.node_ratio is not None: miss = armed = miss * fit.node_ratio[:, t]
        else:
            P = np.asarray(rep.mechanism.treatment_observed[t], float); own = rep.mechanism.treatment[t][fit.regimen.label]
            with np.errstate(all="ignore"): C = np.where((prev > 0) & (own > 0), raw / (prev * own), 1.0)
            C = np.where(np.isfinite(C), C, 1.0); G = (prev * C)[:, None] * P; q = np.asarray(pol, float)
            miss = np.where(ok, np.nansum(q * np.maximum(1 - G / np.clip(G, lo, hi), 0), axis=1), 0)
            armed = miss
            if data.censoring_names and t + 1 in ARMS:
                G2 = prev[:, None] * P * ARMS[t + 1][:, : P.shape[1]]
                armed = np.where(ok, np.nansum(q * np.maximum(1 - G2 / np.clip(G2, lo, hi), 0), axis=1), 0)
            upper |= bool((G[ok] > hi).any()); blind |= bool(data.censoring_names)
        m = float(np.sum((W * omega * miss)[ok]) / n); c = f & (raw < b) & (raw > 0)
        with np.errstate(all="ignore"): own_w = np.where(pnum > 0, nt / pnum, 0) / np.where(raw > 0, raw / np.where(prev > 0, prev, 1), 1)
        mf = float(np.sum((W * omega * own_w * (1 - raw / np.where(b > 0, b, 1)))[c]) / n)
        plan.append(m); arm.append(float(np.sum((W * omega * armed)[ok]) / n)); follow.append(max(m, mf) if pol is not None and data.censoring_names else m)
        e = np.asarray(s.pseudo_outcome - s.targeted, float); w = (W * nt / np.where(b > 0, b, 1))[f]
        r = float(np.sqrt(np.sum(w * e[f] ** 2) / np.sum(w))) if w.sum() > 0 else 0.0; rc = 0.0; z = f & (raw < b) & (raw <= 0)
        if z.any() or c.any():
            v = (W * nt)[z] if z.any() else (W * nt * (1 / np.where(raw > 0, raw, 1) - 1 / b))[c]; ee = e[z] if z.any() else e[c]
            if v.sum() > 0: rc = float(np.sqrt(np.sum(v * ee**2) / v.sum()))
        size.append(max(r, rc)); before = before & f; omega = nt / np.where(b > 0, b, 1); prev = raw; pnum = nt
    tail = np.cumsum(size[::-1])[::-1]
    out = {"plan": float(np.dot(plan, tail)), "arm": float(np.dot(arm, tail)), "follow": float(np.dot(follow, tail))}
    out["stop"] = np.inf if (blind or upper) and any(((fit.cumulative_unbounded[:, s.time - 1] != fit.cumulative[:, s.time - 1]) & s.trained_on).any() for s in fit.steps) else out["plan"]
    out["mass"] = float(np.sum(plan)); out["mass_arm"] = float(np.sum(arm)); out["mass_follow"] = float(np.sum(follow)); out["by_visit"] = arm; out["upper"] = upper; return out


VARIANTS = ("plan", "arm", "follow", "stop")


def reaches(result):
    fits = {(f.regimen.label, f.cause, f.horizon): f for f in result.fits.values()}
    parts = {k: fit_reach(result, f) for k, f in fits.items()}; out = {}
    for name in result.estimates:
        lab, cause, h = result.parameter_index[name]; keys = [(l, cause, h) for l in lab.split(" vs ")]
        if any(k not in fits for k in keys): continue
        cur = fits[keys[0]].influence_curve_scaled
        if len(keys) > 1: cur = cur - fits[keys[1]].influence_curve_scaled
        se = np.sqrt(influence_variance(cur, result.data.cluster))
        out[name] = {v: sum(parts[k][v] for k in keys) / se for v in VARIANTS}
        out[name].update({v: parts[keys[0]][v] for v in ("mass", "mass_arm", "mass_follow")})
        out[name]["clip"] = max(result._max_truncated(fits[k])[0] for k in keys)
    return out
