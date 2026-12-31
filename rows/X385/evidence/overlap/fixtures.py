"""Rebuild the exact fold fixtures, checking for competing causes and ordered records."""
import warnings
warnings.filterwarnings('ignore')
import numpy as np
from tests.unit.test_fold_average_record import (_frame,OWNER,Folds,TMLE,_SequentialEstimator,
    KEEP,ZERO,_alternate,DummyClassifier,DummyRegressor,LTMLE,DynamicRegimen,N)
from prototype import eligible
def partition(self,data,seed=None):
    return Folds(assignment=OWNER,n_folds=3)
for cls in TMLE,_SequentialEstimator:
    cls._folds=partition
    cls._exempt_fold_floor=True
for route in ['point','weighted','long']:
    for flag in [True,False]:
        d=_frame(route=='weighted')
        policy=_alternate(KEEP,ZERO,KEEP)
        opts=dict(n_folds=3,random_state=1,simultaneous=False,outcome_learner=DummyClassifier(),reference='zero')
        if route=='long':
            est=LTMLE([DynamicRegimen("alt",(policy,)),DynamicRegimen("zero",(ZERO,))],pseudo_learner=DummyRegressor(),**opts)
            est._check_levels=flag
            r=est.fit(d,treatment=['A'],baseline=['W'],outcome='Y',weights='w',mechanism_law='target',treatment_probabilities={'A':{j:np.full(N,.5) for j in (0,1)}})
        else:
            est=TMLE(policies=[policy,ZERO],treatment_learner=DummyClassifier(),**opts)
            est._check_levels=flag
            r=est.fit(d,treatment='A',covariates=['W'],outcome='Y',weights='w').single()
        e=next(x for x in r.estimates.values() if x.components)
        print(route,flag,e.inference,e._added,eligible(e),[a._record.fold_scale is not None for a in e.components],[v.inference for v in r.estimates.values()])
