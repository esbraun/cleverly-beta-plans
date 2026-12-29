"""Oracle: labels from the score report rows and the names alone, over the longitudinal rows."""
from common import *
import re, time, dataclasses
def oracle(r):
    rows = r.diagnostics.score_equations().rows
    iso = r.config.isotonic; out = {}
    fl = [(z.regimen, z.cause, z.horizon, z.outcome_floor.few_events) for z in rows if z.outcome_floor is not None]
    for n in r.estimates:
        idx = (r.parameter_index or {}).get(n)
        if r.msm is not None:
            c = next((c for c in (r.config.causes or ()) if n.endswith(f", {c}]")), None)
            out[n] = any(f for g, cc, h, f in fl if c is None or cc is None or cc == c)
        elif n in r.restricted_weights:
            risks = r.restricted_weights[n][1]
            keys = [r.parameter_index[x] for x in risks]
            out[n] = any(f for g, c, h, f in fl for (gg, cc, hh) in keys if g in gg.split(" vs ") and c == cc and (iso or h == hh))
        else:
            gg, cc, hh = idx
            out[n] = any(f for g, c, h, f in fl if g in gg.split(" vs ") and c == cc and (iso or h == hh or h is None))
    return out
def check(tag, r, t0, verbose=False):
    o = oracle(r); bad = []; soft = []
    for n, x in r.estimates.items():
        if o[n] and x.support.label == "supported": bad.append(("SUPPORTED ON FEW", n))
        if x.support.row is not None and o[n] != few(x): (bad if o[n] else soft).append(("label!=oracle", n, o[n], few(x)))
        if x.bootstrap is not None and getattr(x.bootstrap, "support", None) is not None and o[n] and x.bootstrap.support.label == "supported": bad.append(("BOOT", n))
        for j in x.components or ():
            if j.name in o and o[j.name] and j.support.label == "supported": bad.append(("COMP", n, j.name))
    b = r.simultaneous
    if b is not None and any(o.values()) and getattr(b, "support", None) is not None and b.support.label == "supported": bad.append(("BAND supported",))
    lab = [x.support.label for x in r.estimates.values()]
    print(f"{tag:46s} n_est={len(o):3d} few={sum(o.values()):3d} supported={lab.count('supported'):3d} row={next(iter(r.estimates.values())).support.row} band={None if b is None else b.support.label} {time.time()-t0:4.1f}s bad={bad[:4]} extra={soft[:3]}", flush=True)
    return o
