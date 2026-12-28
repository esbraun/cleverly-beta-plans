"""The reach of plan rev 14 with other readings of the error size s_t, from one fitted iterated-mean result.

rev14   the larger of two root mean squares: followers by bounded weight, clipped followers by omitted weight
plain   also the unweighted root mean square of the clipped followers
caps    also the clipped followers by min(omitted weight, k), at the k that gives the largest value
full    `plain`, and followers with a raw 0 no longer replace the other clipped followers: the largest of the root mean squares over
        the followers with a raw 0, over the other clipped followers by omitted weight, and over all clipped followers unweighted
conc    rev 14, but no exemption when one unit (row or cluster) holds over half of a visit's omitted weight
The mass is that of rev 14 (retention at each arm, infinite where the upper bound clips a row at risk).
"""
import numpy as np
from cleverly.inference.influence import influence_variance
from reach_variants import fit_reach as _masses, ARMS  # noqa: F401  (patches the retention fit)

NAMES = ("rev14", "plain", "caps", "conc", "full")


def capped(o, e2):
    """max over k of sum(min(o, k) e2) / sum(min(o, k))."""
    j = np.argsort(o); o, e2 = o[j], e2[j]; tail = np.cumsum(e2[::-1])[::-1]; many = np.arange(o.size, 0, -1)
    head = np.cumsum(o * e2) - o * e2; mass = np.cumsum(o) - o
    return float(np.max((head + o * tail) / (mass + o * many)))


def sizes(result, fit, mass_by_visit):
    data = result.data; W = np.asarray(data.weights, float); num = fit.cumulative_numerator
    unit = np.arange(W.size) if data.cluster is None else np.asarray(data.cluster)
    s = {k: [] for k in ("rev14", "plain", "caps", "full")}; top = 0.0; eff = []
    for st in sorted(fit.steps, key=lambda q: q.time):
        t = st.time - 1; raw, b = fit.cumulative_unbounded[:, t], fit.cumulative[:, t]; f = np.asarray(st.trained_on, bool)
        nt = np.ones(W.size) if num is None else num[:, t]; e2 = np.asarray(st.pseudo_outcome - st.targeted, float) ** 2
        w = (W * nt / np.where(b > 0, b, 1))[f]; r = np.sum(w * e2[f]) / w.sum() if w.sum() > 0 else 0.0
        z = f & (raw < b) & (raw <= 0) & (W * nt > 0); c = f & (raw < b) & (raw > 0) & (W * nt > 0); one = plain = cap = full = 0.0; k = np.nan
        i = z if z.any() else c
        if i.any():
            o = (W * nt)[i] if z.any() else (W * nt * (1 / np.where(raw > 0, raw, 1) - 1 / b))[i]
            one = np.sum(o * e2[i]) / o.sum(); base = (W * nt)[i]; plain = np.sum(base * e2[i]) / base.sum(); cap = capped(o, e2[i])
            per = np.bincount(np.unique(unit[i], return_inverse=True)[1], weights=o); top = max(top, per.max() / per.sum()); k = per.sum() / per.max()
        a = z | c
        if a.any(): full = max(np.sum((W * nt * e2)[a]) / (W * nt)[a].sum(), one)
        if c.any(): o = (W * nt * (1 / np.where(raw > 0, raw, 1) - 1 / b))[c]; full = max(full, np.sum(o * e2[c]) / o.sum())
        s["full"].append(max(r, full)); s["rev14"].append(max(r, one)); s["plain"].append(max(r, one, plain)); s["caps"].append(max(r, one, cap)); eff.append(k)
    out = {k: float(np.dot(mass_by_visit, np.cumsum(np.sqrt(v)[::-1])[::-1])) for k, v in s.items()}
    out["conc"] = np.inf if top > .5 else out["rev14"]; out["top"] = top
    return out


def reaches(result, keys_of):
    """`keys_of`: name -> list of (fit, slope)."""
    out = {}; cache = {}
    for name, parts in keys_of.items():
        cur = 0; tot = dict.fromkeys(NAMES, 0.0); top = 0
        for fit, slope in parts:
            if id(fit) not in cache:
                m = _masses(result, fit); cache[id(fit)] = {k: v if m["upper"] is False else np.inf for k, v in sizes(result, fit, m["by_visit"]).items() if k != "top"} | {"top": 0}
            cur = cur + slope * fit.influence_curve_scaled
            for k in NAMES: tot[k] += abs(slope) * cache[id(fit)][k]
        se = np.sqrt(influence_variance(cur, result.data.cluster)); out[name] = {k: v / se for k, v in tot.items()}
    return out
