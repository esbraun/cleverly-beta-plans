"""Size of the new group by X32a's rule at the additive form's ratios (10,000 draws of addform.py, form x). python size4.py"""
import numpy as np
from tests.studies import repeated_sizing as s
from tests.studies.evidence.registry import Margins
m=Margins();a=[.991,.981,.985];x={f"x{i}__a{i}":r for i,r in enumerate(a)};corr=lambda l:np.eye(len(l))
for d in(3200,10000): g=s.calibration_groups(x,d,corr);print("pilot",d,"pass at 5,600 with known ratios",round(np.prod(s.calibration_pass(m,5600,np.array(a))),4),"with pilot error",round(s.calibration_family_pass_probability(m,5600,g,s.heterogeneity_bound(g)),4),"size asked for",s.calibration_replicates(m,x,d,corr))
