import warnings; warnings.simplefilter("ignore")
import numpy as np
import tests.unit.test_stratified_drtmle_exact as t
f = t.rows(); v = f["V"].to_numpy()
route="complete_three_arm"
r = t.fit(f, route, guard=("Q",))
fl = r.fluctuations["mean"]
s=0; ins = v==s
a = t.fit(t.subset(f, s), route, stratum=s, guard=("Q",))
fa = a.fluctuations["mean"]
print("Q* diff", {k: np.max(np.abs(fl.targeted.arms[k][ins]-fa.targeted.arms[k])) for k in fa.targeted.arms})
print("g* diff", np.max(np.abs(np.asarray(fl.mechanism.propensity)[ins]-np.asarray(fa.mechanism.propensity))))
R, Ra = fl.reduction.reduced, fa.reduction.reduced
for nm in ("qr","gr1","gr2"):
    print(nm, np.max(np.abs(getattr(R,nm)[ins]-getattr(Ra,nm))))
print("scores pooled", fl.score, fl.mechanism.score, fl.reduction.score)
print("scores subset", fa.score, fa.mechanism.score, fa.reduction.score)
for n,e in a.estimates.items():
    d = r[f"{n}[V={s}]"].influence_curve[ins]*ins.mean() - e.influence_curve
    print(n, "psi", r[f"{n}[V={s}]"].psi - e.psi, "maxcurve", np.max(np.abs(d)), "by arm", [np.max(np.abs(d[f.A3.to_numpy()[ins]==k])) for k in (0,1,2)])
