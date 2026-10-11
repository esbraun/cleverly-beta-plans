import warnings; warnings.simplefilter("ignore")
import numpy as np
import tests.unit.test_stratified_drtmle_exact as t
f = t.rows(); v = f["V"].to_numpy()
route="complete_three_arm"
r = t.fit(f, route, guard=("Q",))
s=0; ins = v==s
a = t.fit(t.subset(f, s), route, stratum=s, guard=("Q",))
R, Ra = r.nuisance.reduced, a.nuisance.reduced
print("prop", np.max(np.abs(r.nuisance.propensity.values[ins]-a.nuisance.propensity.values)))
print("Q0", {k: np.max(np.abs(r.nuisance.outcome.arms[k][ins]-a.nuisance.outcome.arms[k])) for k in a.nuisance.outcome.arms})
for nm in ("qr","gr1","gr2"):
    d = getattr(R,nm)[ins]-getattr(Ra,nm)
    print(nm, np.max(np.abs(d), axis=0))
print(r.nuisance.arms, a.nuisance.arms, r.data.arm_codes, a.data.arm_codes, r.data.treatment_levels, a.data.treatment_levels)
