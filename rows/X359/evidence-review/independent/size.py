import numpy as np
from tests.studies import repeated_sizing as s
from tests.studies.evidence.registry import Margins
m=Margins()
for a in [[.986,.972,.979],[.985,1.014,.986,.972,.979],[1.,1.,1.]]:
    x={f"x{i}__a{i}":r for i,r in enumerate(a)}
    corr=lambda labels:np.eye(len(labels))
    g=s.calibration_groups(x,3200,corr)
    print(round(np.prod(s.calibration_pass(m,5600,np.array(a))),4),
          round(s.calibration_family_pass_probability(m,5600,g,s.heterogeneity_bound(g)),4),
          s.calibration_replicates(m,x,3200,corr))
