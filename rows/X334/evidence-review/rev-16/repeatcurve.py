import warnings
warnings.filterwarnings("ignore")
import numpy as np
from dataclasses import replace
from tests.studies import canonical_hazard_time_varying_multinode as h
from cleverly.inference.influence import median_estimates,with_precedent_status
from cleverly._support import experimental_for
rows=[]
for i in range(40):
    d,truth=h.draw_from_seed('multinode',2000,73100+i)
    fit=h.LTMLE(h.regimens(),reference=h.REFERENCE,n_folds=2,repeats=2,simultaneous=False,
      survival_model='hazard',targeting=h.ALGORITHM,tol=h.TOL,random_state=0,
      **h.learners('both_correct')).fit(d,**h.law.LAW.columns())
    for label in ['policy','rule']:
        name=h.contrast_name(label,3)
        parts=[r.estimates[name] for r in fit.repeats]
        def merge(xs):
            return median_estimates(with_precedent_status([{name:x} for x in xs]))[name]
        med=merge(parts);flags=[];changed=[]
        for e in parts:
            flag=e.std_error>1.3000000013*np.sqrt(e.variance)
            flags.append(flag)
            changed.append(replace(e,support=experimental_for(e.support,'Flagged.')) if flag else e)
        failed=False
        try:merge(changed)
        except ValueError as err:
            assert 'different support records' in str(err)
            if not any(x[0] for x in rows):print(i,label,[round(float(e.std_error/np.sqrt(e.variance)),4) for e in parts],err)
            failed=True
        fixed=replace(med,support=experimental_for(med.support,'Flagged split.')) if any(flags) else med
        t=truth[name];hit=lambda x:x.ci[0]<=t<=x.ci[1]
        rows.append([failed,any(flags),all(flags),hit(med),abs(t-med.psi)<=1.959964*med.std_error,hit(fixed),fixed._added>0,abs(t-med.psi)<=1.959964*np.std(med.influence_curve,ddof=1)/np.sqrt(med.n)])
print('mixed failures, any, both, rev15 median, normal adjusted, fixed, median has T, normal curve')
print(len(rows),np.mean(rows,0))
