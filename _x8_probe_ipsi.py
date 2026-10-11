import warnings; warnings.simplefilter("ignore")
import numpy as np
from cleverly.estimators import TMLE
from cleverly.interventions import Incremental
from tests.unit import _stratified_alternating_support as s
f = s.frame(2000)
r = TMLE(incremental=[Incremental(2.0), Incremental(0.5)], **s.settings()).fit(f, outcome="Y", treatment="A", covariates=["W","V"], strata=["V"]).single()
for k, e in r.estimates.items(): print(k, round(e.psi, 6), round(e.std_error, 6))
fl = r.fluctuations["ipsi"]
print("eps", fl.epsilon, "score", np.max(np.abs(fl.score)), "mech eps", fl.mechanism.epsilon, "mech score", np.max(np.abs(fl.mechanism.score)))
v = f["V"].to_numpy()
mix = sum(np.mean(v==c)*r[f"ey_ipsi[odds x2][V={c}]"].psi for c in range(3))
print("mixture", mix, r["ey_ipsi[odds x2]"].psi)
