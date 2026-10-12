import time, numpy as np
from tests.studies.point_survival_hazard_design import *
from tests.studies.point_survival_common import static, efficiency_sd, Target
from cleverly.datasets import point_survival_truth
for kappa in (1.0, 0.5, 0.2, 0.1, 0.05):
    sc=smono(kappa)
    truth=point_survival_truth(static(1,(0,1)), **sc.law_keywords())[:,0]
    fits=[limit_influence(sc,1,t) for t in (1,2,3,4,5)]
    print(kappa, np.round(truth,6), [round(f.psi-truth[i],12) for i,f in enumerate(fits)], violation_share(kappa), expected_events(kappa,1), expected_events(kappa,0))
t=time.time(); k=solve_kappa(); print("kappa", k, violation_share(k), expected_events(k,1), expected_events(k,0), time.time()-t)
