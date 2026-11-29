import time, warnings, sys
import numpy as np
warnings.simplefilter("ignore")
sys.path.insert(0, "/home/user/cleverly-tmle")
from tests.studies import canonical_adaptive_iptw as s
from cleverly.estimators import iptw as mod
orig = mod.settings_refusal
mod.settings_refusal = lambda setting: orig(lambda name: 1 if name == "repeats" else setting(name))
o2 = mod.AdaptiveIPTW._check_iptw
def patched(self, data):
    cf = self.cross_fit
    object.__setattr__(self, "cross_fit", False)
    try: o2(self, data)
    finally: object.__setattr__(self, "cross_fit", cf)
mod.AdaptiveIPTW._check_iptw = patched
def T(label, fn, k=3):
    ts=[]
    for i in range(k):
        t0=time.perf_counter(); fn(i); ts.append(time.perf_counter()-t0)
    print(f"{label}: median {np.median(ts):.2f}s")
def pd_reg(i):
    f = s.draw_frame("pd", 2000, 10+i)
    s._estimator(s.DEGREE["pd"], seed=i, repeats=5, interventions=s.pd_regimes()).fit(
        f, outcome="Y", treatment="A", covariates=list(s.laws.P_COLUMNS),
        treatment_probabilities=s.known_mechanism("pd", f)).single()
def pd_arm(i):
    f = s.draw_frame("pd", 2000, 10+i)
    s._estimator(s.DEGREE["pd"], seed=i, repeats=5).fit(
        f, outcome="Y", treatment="A", covariates=list(s.laws.P_COLUMNS),
        treatment_probabilities=s.known_mechanism("pd", f)).single()
def vl(i):
    f = s.draw_frame("vl1", 2000, 10+i)
    s._estimator(s.DEGREE["vl"], treatment=s.laws.ValidityLogistic("lsb", 2000), seed=i, estimands=["ey1"], repeats=5).fit(
        f, outcome="Y", treatment="A", covariates=["W1","W2"]).single()
def p_corr(i):
    f = s.draw_frame("p", 3000, 10+i)
    s._estimator(s.DEGREE["p"], treatment=s.laws.p_mechanism("correct", 3000), seed=i, repeats=5).fit(
        f, outcome="Y", treatment="A", covariates=list(s.laws.P_COLUMNS)).single()
def ma_reg(i):
    f = s.draw_frame("ma", 7000, 10+i)
    s._estimator(s.DEGREE["ma"], treatment=s.laws.CellFrequency(), missingness=s.laws.CellFrequency(), seed=i, interventions=s.ma_regimes()).fit(
        f, outcome="Y", treatment="A", covariates=["W"], delta="Delta", treatment_delta="DeltaA").single()
def rm_cf(i):
    f = s.draw_frame("rm", 3000, 10+i)
    s._estimator(s.DEGREE["rm"], treatment=s.laws.CellFrequency(), missingness=s.laws.CellFrequency(), seed=i, interventions=s.rm_regimes()).fit(
        f, outcome="Y", treatment="A", covariates=["W"], delta="Delta").single()
for lab, fn in [("pd arms known repeats=5", pd_arm), ("pd regimes known repeats=5", pd_reg), ("vl1 lsb repeats=5", vl), ("p correct repeats=5 n=3000", p_corr), ("ma regime crossfit n=7000", ma_reg), ("rm regimes crossfit n=3000", rm_cf)]:
    T(lab, fn)
