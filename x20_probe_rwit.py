import time, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from tests.studies import canonical_ctmle_selector as S
from cleverly.estimators import logistic_plugin
d = pd.read_csv('tests/canonical/ctmle_selector/replicates.csv.gz', float_precision='round_trip')
R = d[d.implementation=="r-ctmle"].set_index(["scenario","replicate"])
for scen in ["binary_discrete","binary_greedy","binary_ordered"]:
    for rep in range(10):
        t0=time.time()
        frame, _ = S.draw_scenario(scen, S.PRIMARY_N, rep)
        res = S.fit_cleverly(frame, scen)
        lp = logistic_plugin(res)["ate"]
        r = R.loc[(scen, rep)]
        print(scen, rep, f"{res['ate'].psi - r.estimate:+.2e}", f"{lp.plugin_logistic_std_error:.8f}", f"{r.std_error:.8f}", f"{res['ate'].plugin_std_error:.8f}", res.ctmle_selection.selected_covariates, lp.correction_applied, f"{time.time()-t0:.1f}s")
