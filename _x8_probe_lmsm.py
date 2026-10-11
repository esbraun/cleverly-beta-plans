import warnings; warnings.simplefilter("ignore")
import numpy as np
from dataclasses import replace
from cleverly.estimators import TMLE
from cleverly.msm import MSM
from tests.unit import _stratified_alternating_support as s
f = s.frame(2000)
def fit(frame, msm, strata=True, **kw):
    return TMLE(msm=msm, **s.settings(**kw)).fit(frame, outcome="Y", treatment="A", covariates=["W","V"], **({"strata":["V"]} if strata else {})).single()
for link in ("logit", "log"):
    msm = MSM.linear(modifiers=("W",), link=link)
    r = fit(f, msm); u = fit(f, msm, strata=False)
    print(link, {k: round(e.psi,5) for k,e in r.estimates.items()})
    print(" marginal identical:", all(r[k].psi == u[k].psi for k in u.estimates))
    fl = r.fluctuations["msm"]; nested = fl.stratified
    print(" nested eps", nested.epsilon.round(4), "score", np.max(np.abs(nested.score)), nested.projection.trace[-1])
    # subset oracle
    for c in range(3):
        sub = f[f.V==c].reset_index(drop=True)
        o = TMLE(msm=msm, **s.settings()).fit(sub, outcome="Y", treatment="A", covariates=["W","V"]).single()
        print("  stratum", c, max(abs(o[k].psi - r[f"{k}[V={c}]"].psi) for k in o.estimates))
