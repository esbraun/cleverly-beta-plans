"""Review 2 check: wall and CPU time of the four pd_repeats fits at repeats=5 (refusal bypassed as smoke4.py)."""
import time, warnings, sys, os
import numpy as np
warnings.simplefilter("ignore")
sys.path.insert(0, "/home/user/cleverly-tmle")
from tests.studies import canonical_adaptive_iptw as s
from cleverly.estimators import iptw as mod
orig = mod.settings_refusal
mod.settings_refusal = lambda setting: orig(lambda name: 1 if name == "repeats" else setting(name))
def run(form, regimes, i):
    f = s.draw_frame("pd", 2000, 10+i)
    kw = dict(interventions=s.pd_regimes()) if regimes else dict(estimands=list(s.PD_ARM_KEYS))
    s._estimator(s.DEGREE["pd"], form=form, seed=i, repeats=5, **kw).fit(
        f, outcome="Y", treatment="A", covariates=list(s.laws.P_COLUMNS),
        treatment_probabilities=s.known_mechanism("pd", f)).single()
run("targeted", False, 99)
for form in ("targeted", "one_step"):
    for regimes in (False, True):
        w, c = [], []
        for i in range(3):
            t0, p0 = time.perf_counter(), time.process_time()
            run(form, regimes, i)
            w.append(time.perf_counter()-t0); c.append(time.process_time()-p0)
        print(f"{form:9s} {'regimes' if regimes else 'arms':7s} wall {np.median(w):.2f}s cpu {np.median(c):.2f}s threads={os.environ.get('OMP_NUM_THREADS')}")
