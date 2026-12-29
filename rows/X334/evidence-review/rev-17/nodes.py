import warnings,numpy as np
warnings.filterwarnings('ignore')
from tests.studies import canonical_hazard_time_varying_multinode as h
from cleverly.longitudinal.regimen import _held_plan
from cleverly._support import experimental_for
from cleverly.study import _narrow_bands
from cleverly.estimators.serialize import loads,dumps
from dataclasses import replace
try: _held_plan("x",(0,1,0),3)
except Exception as e: print(type(e).__name__)
for mod,key in [(h.held,"three_arm"),(h,"multinode")]:
    d,t=mod.draw_from_seed(key,2000,73192)
    r=mod.fit(key,d,simultaneous=True)
    print(key,r.data.treatment_held,r.simultaneous.support.label)
    for name,e in r.estimates.items():
        if not e.components: continue
        a,b=[arm._record.population for arm in e.components]
        assert a is b
        print(name,len(a.nodes),sum(not r.data.is_held_node(i+1) for i in range(len(a.nodes))),round(e.std_error/np.sqrt(e.variance),3))
print(h.law.LAW.columns())
print(h.regimens())
print(loads(dumps(r)).simultaneous.support==r.simultaneous.support)
