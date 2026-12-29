import warnings
warnings.filterwarnings('ignore')
from dataclasses import replace
import numpy as np
from tests.studies import canonical_hazard_time_varying_multinode as h
from cleverly.longitudinal.estimator import _refit_bound,_with_support_of
from cleverly._support import experimental_for
rows=[]
for i in range(30):
    d,truth=h.draw_from_seed('multinode',2000,86200+i)
    from tests.studies.hazard_time_varying_multinode_properties import iterated_fit;fit=iterated_fit('multinode',d)
    replay=_refit_bound(fit,fit.repeats[0],(.05,1.))
    for label in ['rule','policy']:
        name=h.contrast_name(label,3);a=fit[name];b=replay.estimates[name];t=truth[name]
        if not (a.supplies_inference and b.supplies_inference):continue
        factor=lambda e:e.std_error/np.sqrt(e.variance)
        old,new=[factor(e)>1.3000000013 for e in [a,b]]
        reason='Hidden bound raised SE.'
        tagged=replace(a,support=experimental_for(a.support,reason)) if old else a
        inherit=lambda source:_with_support_of(b,source,few={name:None})
        stamp=lambda e:replace(e,support=experimental_for(e.support,reason)) if new and reason not in e.support.reason else e
        wrong=stamp(inherit(tagged));fixed=stamp(inherit(a))
        stale=(reason in wrong.support.reason)!=new
        if stale and not any(x[2] for x in rows):print(i,label,round(factor(a),4),round(factor(b),4),wrong.support.label,fixed.support.label)
        bare=replace(b);object.__setattr__(bare,'_added',0.)
        hit=lambda e:e.ci[0]<=t<=e.ci[1]
        rows.append([old,new,stale,(reason in fixed.support.reason)!=new,hit(b),abs(t-b.psi)<=1.959964*bare.std_error,hit(b if new else bare)])
print('old,new,stale,fixed stale,15,normal,A before/after label fix',len(rows),np.mean(rows,0))
