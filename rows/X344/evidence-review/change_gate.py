import numpy as np, pandas as pd
from tests.studies import calibration_columns as c
from tests.unit.test_calibration_columns_design import _planted
a=pd.DataFrame({"group":"S5","replicate":range(3000)})
for clock in c.CURVES:
    for k,v in dict(p=np.where(a.replicate<150,.01,.5),columns_min=16,columns_max=16,models=10,main_models=10,interaction_models=0,treatment_models=0).items(): a[f"{clock}_{k}"]=v
print(c.gate_verdicts(a)[["cell","reading","wilson_high","verdict","columns_min","columns_max","main_share"]])
