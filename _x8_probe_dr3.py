import warnings; warnings.simplefilter("ignore")
import numpy as np
import tests.unit.test_stratified_drtmle_exact as t
f = t.rows()
v = f["V"].to_numpy()
for p in t.CASES:
    route, guard, reduction = p.values
    r = t.fit(f, route, guard=guard, reduction=reduction)
    red = r.fluctuations["mean"].reduction
    worst = 0; wc = 0
    for s in (0,1,2):
        a = t.fit(t.subset(f, s), route, stratum=s, guard=guard, reduction=reduction)
        ins = v == s
        for n, e in a.estimates.items():
            worst = max(worst, abs(r[f"{n}[V={s}]"].psi - e.psi))
            wc = max(wc, np.max(np.abs(r[f"{n}[V={s}]"].influence_curve[ins]*ins.mean() - e.influence_curve)))
    print(p.id, red.rounds, red.exit_reason, "psi diff %.2e curve diff %.2e" % (worst, wc))
