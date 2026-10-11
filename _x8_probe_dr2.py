import warnings; warnings.simplefilter("ignore")
import numpy as np
from cleverly.estimators import DRTMLE
from tests.unit import _stratified_alternating_support as s
f = s.frame(1500)
for name, roles, kw in [("binary", {}, {}), ("dvdl", dict(outcome="Yobs", delta="Delta"), dict(randomized=True)), ("composite", dict(outcome="Yobs", delta="Delta"), {})]:
    for strata in (False, True):
        r = DRTMLE(guard=("Q","g"), estimands=("ey","ate"), **kw, **s.drtmle_settings()).fit(f, **{"outcome":"Y","treatment":"A","covariates":["W","V"], **({"strata":["V"]} if strata else {}), **roles}).single()
        red = r.fluctuations["mean"].reduction
        print(name, strata, red.rounds, red.exit_reason, red.trace[-2][1:4] if len(red.trace)>1 else None, red.converged)
