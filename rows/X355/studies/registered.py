"""The registered long-horizon draws with an empty history, and each plan's share there.

    python registered.py SLUG SET FIRST:LAST PLAN[,PLAN...] OUT.csv

SET is a primary scenario or a property fit set.  Nothing is fitted: a share adds, over the
treatment paths whose last step no follower took although some unit is at risk after the path before it, the chance
that the plan sends a person down that path under the exact law of the cell.
"""
import sys
import numpy as np
from tests import discrete_law_longitudinal_horizon as H
from tests.studies import long_horizon_properties as P
from tests.studies.evidence.registry import registered

slug, name, span, plans, out = sys.argv[1:6]; first, last = map(int, span.split(":")); plans = plans.split(",")
record = next(r for r in registered() if r.slug == slug); module = record.runner(); props = record.properties()
S = next((s for v in vars(module).values() if isinstance(v, tuple) and v and type(v[0]).__name__ == "Scenario" for s in v if s.name == name), None)
if S is not None: K, m, law, n = S.K, S.m, S.law, S.n
else:
    F = next(f for f in P.fit_sets(props.TAG) if f.name == name); K, m, law, n = F.K, F.m, F.law, F.n
sup, w = H.support(K, m), H.masses(K, m, law); w = w / w.sum(); last_ = np.where(sup.kind == 0, sup.end - 1, sup.end); code, reach = np.zeros(sup.rows, int), {q: {} for q in plans}
ratio = {q: H._ratios(K, m, H.gformula(K, m, q, law), law) for q in plans}
for t in range(1, K + 1):
    code = code * m + np.where(last_ >= t, sup.arm[:, t - 1], 0); on = last_ >= t
    for q in plans: reach[q][t] = np.bincount(code[on], (w * ratio[q][:, t - 1])[on], m**t)
with open(out, "a") as sink:
    for r in range(first, last):
        d = module.draw_scenario(name, n, r)[0] if S is not None else P.draw((props.TAG, name, r, 1, n))
        h, on, share = np.zeros(n, int), np.ones(n, bool), dict.fromkeys(plans, 0.0)
        for t in range(1, K + 1):
            a = d[f"A{t}"].to_numpy(); risk = on & np.isfinite(a); held = np.bincount(h[risk], minlength=m ** (t - 1)) > 0
            on = risk & (d[f"C{t}"].to_numpy() == 1); h = h * m + np.where(on, np.nan_to_num(a), 0).astype(int)
            empty = (np.bincount(h[on], minlength=m**t) == 0) & np.repeat(held, m)
            for q in plans: share[q] += float(empty @ reach[q][t])
        if any(share.values()): print(name, n, r, *(f"{share[q]:.6f}" for q in plans), sep=",", file=sink, flush=True)
