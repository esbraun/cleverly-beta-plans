import warnings; warnings.simplefilter("ignore")
import tests.studies.ovb_limit_coverage as O, pandas as pd
from cleverly.validation._interpretation import fit_configuration
from cleverly.sensitivity.omitted_variable import omitted_variable_bounds as ob
import collections; c=collections.Counter()
for s in range(12):
    x=O.fit("O2",O.draw_from_seed("O2",2000,s)[0])
    for lab in O.CELLS["O2"].parameters:
        q,n=O.parameter_result("O2",x,lab); c[lab,fit_configuration(q,n).inference,fit_configuration(q,n).min_event_count is not None and ob(q,n,cf_y=.3,cf_d=.2,rho=1.).limit_reading.rung]+=1
print("main",dict(c)); d=pd.read_csv("tests/canonical/ovb_limit_coverage/cells.csv"); print(d[["scenario","parameter","inference","weighted","targeting"]+[k for k in ("ratio_route",) if k in d]].to_string())
