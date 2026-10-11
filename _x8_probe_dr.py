import warnings; warnings.simplefilter("ignore")
import numpy as np, sys
from cleverly.estimators import DRTMLE
from tests.unit import _stratified_alternating_support as s
f = s.frame(1500)
routes = {
 "binary": dict(),
 "three_arm": dict(treatment="A3"),
 "dvdl": dict(outcome="Yobs", delta="Delta"),
 "dvdl3": dict(outcome="Yobs", delta="Delta", treatment="A3"),
 "composite": dict(outcome="Yobs", delta="Delta"),
 "composite_mt": dict(treatment="Amiss", treatment_delta="DeltaA"),
}
for name, roles in routes.items():
    for guard in [("Q","g"),("Q",),("g",)]:
        if name.startswith("dvdl") and guard != ("Q","g"): continue
        kw = dict(randomized=True) if name.startswith("dvdl") else {}
        try:
            r = DRTMLE(guard=guard, estimands=("ey","ate"), **kw, **s.drtmle_settings()).fit(f, **{"outcome":"Y","treatment":"A","covariates":["W","V"],"strata":["V"], **roles}).single()
            fl = r.fluctuations["mean"]; red = fl.reduction
            print(name, guard, "ate", round(r["ate"].psi,4), [round(r[f"ate[V={c}]"].psi,4) for c in range(3) if f"ate[V={c}]" in r.estimates], "rounds", red.rounds, red.exit_reason, red.failure, "eps", fl.epsilon.shape)
        except Exception as e:
            import traceback; print(name, guard, "ERR", type(e).__name__, str(e)[:300]); traceback.print_exc(limit=-3)
