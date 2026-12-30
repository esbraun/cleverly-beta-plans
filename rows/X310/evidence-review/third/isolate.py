from pathlib import Path
import contextlib,warnings,importlib,traceback
from unittest.mock import patch
from tests.unit import test_simulated_confounding_longitudinal as s
from cleverly.validation import planned_refits
from cleverly.learners import random_partition
warnings.simplefilter('ignore')
with Path(__file__).with_suffix('.txt').open('w',encoding='utf8',newline='\n',buffering=1) as out,contextlib.redirect_stdout(out):
 for module in ['sensitivity._simulated_confounding_longitudinal','validation.refute','validation._learner_cost','validation._planned_refits']:
    m=importlib.import_module('cleverly.'+module)
    for args in [(5,1),(2,3)]:
        with patch.object(m,'given_splits',lambda result:None):
            try:s.test_the_replays_of_a_longitudinal_fit_on_given_splits_keep_them(*args)
            except Exception as exc:print(module,args,type(exc).__name__,traceback.extract_tb(exc.__traceback__)[-1].lineno)
            else:print(module,args,'survived')
 r=s._ltmle(n_folds=2,repeats=3,q_bounds=(-10.,10.)).fit(s._panel(seed=0),**s.COLUMNS)
 q=r.estimator.refit(r.data,frozen_folds=tuple(random_partition(400,2,seed=i+17) for i in range(3)))
 for mode in [True,False]:
    with patch.object(m,'given_splits',m.given_splits if mode else lambda result:None):
        try:print('preview',mode,planned_refits(q,estimand=s.CONTRAST,tests=('random_common_cause',),n_replicates=2,random_state=3))
        except Exception as exc:print('preview',mode,type(exc).__name__,str(exc)[:110])
