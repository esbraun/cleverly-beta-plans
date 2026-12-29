import warnings
warnings.filterwarnings('ignore')
from tests.studies import canonical_hazard_time_varying_multinode as h
from cleverly.estimators.serialize import dumps,loads
from cleverly.inference.influence import ParameterEstimate as PE
from cleverly._support import experimental_for
import numpy as np
from dataclasses import replace
rows=[]
for i in range(16):
 d,truth=h.draw_from_seed('multinode',2000,73190+i)
 fit=h.fit('multinode',d);blob=dumps(fit);calls=[]
 original=PE.__post_init__
 def counted(self):
    calls.append(1);original(self)
 PE.__post_init__=counted
 try: loaded=loads(blob)
 finally:PE.__post_init__=original
 for label in ['rule','policy']:
    name=h.contrast_name(label,3);e=loaded[name];t=truth[name]
    assert e.ci==fit[name].ci and not calls
    flag=e.std_error>1.3000000013*np.sqrt(e.variance)
    fixed=replace(e,support=experimental_for(e.support,'Flagged.')) if flag else replace(e)
    if not flag:object.__setattr__(fixed,'_added',0.)
    hit=lambda x:x.ci[0]<=t<=x.ci[1]
    rows.append([flag,e.support!=fixed.support,e.std_error!=fixed.std_error,hit(e),abs(e.psi-t)<=1.959964*np.sqrt(e.variance),hit(fixed)])
print('calls, n, flagged, reason changed, SE changed, 15, normal, rebuilt A',len(calls),len(rows),np.mean(rows,0))
