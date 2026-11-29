import time, warnings, sys
import numpy as np
warnings.simplefilter("ignore")
sys.path.insert(0, "/home/user/cleverly-tmle")
from tests.studies import canonical_adaptive_iptw as s
from cleverly.estimators import iptw as mod

def t(label, fn):
    t0=time.perf_counter(); r=fn(); dt=time.perf_counter()-t0
    print(f"{label}: {dt:.2f}s", {k: round(float(v.psi),4) for k,v in list(r.estimates.items())[:4]}, r.inference_status)
    return r

f = s.draw_frame("pd", 2000, 1)
t("pd_arms known n=2000", lambda: s.fit_pd_arms(f, 2000, 1))
t("pd_regimes known", lambda: s.fit_pd_regimes(f, 2000, 1))
t("pd_regimes estimated", lambda: s.fit_pd_regimes(f, 2000, 1, known=False))
fm = s.draw_frame("ma", 2000, 1)
t("ma_crossfit arms n=2000", lambda: s.fit_ma(fm, 2000, 1, mode="crossfit"))
fr = s.draw_frame("rm", 3000, 1)
t("rm insample", lambda: s.fit_rm(fr, 3000, 1))
# lift R17: bypass the condition
orig = mod.AdaptiveIPTW._check_iptw
def patched(self, data):
    ints = self.interventions
    cf = self.cross_fit
    try:
        object.__setattr__(self, "cross_fit", False)
        orig(self, data)
    finally:
        object.__setattr__(self, "cross_fit", cf)
    if self.cross_fit and int(self.n_folds) < 3:
        raise RuntimeError
mod.AdaptiveIPTW._check_iptw = patched
def rm_cf():
    return (s._estimator(s.DEGREE["rm"], treatment=s.laws.CellFrequency(), missingness=s.laws.CellFrequency(),
            folds=10, seed=1, interventions=s.rm_regimes())
            .fit(fr, outcome="Y", treatment="A", covariates=["W"], delta="Delta").single())
r = t("rm crossfit (R17 lifted)", rm_cf)
print("truth", {k: round(v,4) for k,v in s.truths("rm").items()})
