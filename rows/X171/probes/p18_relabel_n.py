"""X171 p18: arm-relabel gap at two n, in SE units (findings review 2, F7 item 4).

Run from a cleverly-tmle clone: python <plans>/rows/X171/probes/p18_relabel_n.py <n>
Same configuration as p17 default (unpenalized libraries, default tolerances, in-sample,
CoxHazard("main") for every intensity, law CT seed 7). Prints, for the initial and the targeted
estimates, the max abs difference between the original coding and A -> 1 - A with the regimes'
levels swapped, and the max of |difference| / SE over every target (SE of the original coding).
"""
import sys, os, warnings, json
import numpy as np
sys.path.insert(0, os.getcwd())
from cleverly.survival import ContinuousLongitudinalTMLE, CoxHazard
from cleverly.survival import engine as E, _longitudinal_nuisance as N
from tests.studies import continuous_time_longitudinal_law as laws
E.LASSO_C = ()
orig_init = N._SoftLogistic.__init__
N._SoftLogistic.__init__ = lambda self, C, rs: orig_init(self, np.inf, rs)
warnings.simplefilter("ignore")
n = int(sys.argv[1])
base = laws.sample_ct(n, 7)
cox = [CoxHazard("main")]
def fit(frame, regimes):
    e = ContinuousLongitudinalTMLE([10.0, 20.0], regimes=regimes, reference="never",
        causes=laws.CAUSES, cross_fit=False, random_state=0, hazard_library=cox,
        visit_library=cox, censoring_library=cox)
    return e.fit(frame, **laws.COLUMNS)
flip = base.copy(); flip["A"] = 1 - flip["A"]
ra = fit(base, {"always": 1, "never": 0}); rb = fit(flip, {"always": 0, "never": 1})
num = lambda v: getattr(v, "psi", v)
ta, tb = dict(ra.items()), dict(rb.items())
out = {"n": n}
ia, ib = ra.initial_estimates, rb.initial_estimates
ia = dict(ia.items()) if hasattr(ia, "items") else ia
ib = dict(ib.items()) if hasattr(ib, "items") else ib
d0 = {k: abs(num(ia[k]) - num(ib[k])) for k in ia if k in ib}
out["initial_max"] = max(d0.values()); out["initial_key"] = max(d0, key=d0.get)
d = {k: abs(num(ta[k]) - num(tb[k])) for k in ta if k in tb}
r = {k: d[k] / ta[k].std_error for k in d if ta[k].std_error and k.startswith(("cif", "ate"))}
r0 = {k: d0[k] / ta[k].std_error for k in d0 if k in ta and ta[k].std_error and k.startswith(("cif", "ate"))}
out.update(targeted_max=max(d.values()), targeted_key=max(d, key=d.get),
           targeted_max_over_se=max(r.values()), targeted_se_key=max(r, key=r.get),
           initial_max_over_se=max(r0.values()))
print(json.dumps(out))
