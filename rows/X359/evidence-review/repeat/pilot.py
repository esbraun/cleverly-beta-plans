import numpy as np
from tests.studies import projection_methods_properties as p, repeated_sizing as s
from tests.studies.evidence.registry import Margins
from dataclasses import replace
from unittest.mock import patch
group=replace(p.study.GROUP_BY_LABEL['dr_known_4k'],label='dr_known_three_4k')
with patch.object(p.study,'GROUPS',(group,)):
    print('keys',len(p.payloads(10000,'pilot')))
with patch.object(p.study,'GROUPS',(replace(group,replicates=10000),)):
    print('pilot keys',len(p.payloads(10000,'pilot')))
rng=np.random.default_rng(359)
a=np.array([.991,.981,.985])
x={f't{i}__arm{i}':v for i,v in enumerate(a)}
corr=lambda l:np.eye(len(l))
for d in [5600,10000]:
    g=s.calibration_groups(x,d,corr)
    p0=s.calibration_family_pass_probability(Margins(),5600,g,s.heterogeneity_bound(g))
    print(d,p0,s.calibration_replicates(Margins(),x,d,corr),np.std(a[1]*np.sqrt((d-1)/rng.chisquare(d-1,10000))))
