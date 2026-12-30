from pathlib import Path
import contextlib,traceback,warnings
from unittest.mock import patch
from tests.unit.test_simulated_confounding_longitudinal import _ltmle,_panel,COLUMNS,CONTRAST,ConfounderStrengthGrid,simulated_confounding
from cleverly.learners.crossfit import Folds,random_partition,given_splits
from cleverly.longitudinal import LTMLE
from cleverly.validation import planned_refits
from cleverly.validation._learner_cost import _repeat_options
warnings.simplefilter('ignore')
def run(k,b):
    r=_ltmle(n_folds=k,repeats=b,q_bounds=(-10.,10.)).fit(_panel(seed=0),**COLUMNS)
    splits=(Folds.single(400),)+tuple(random_partition(400,5,seed=i+17) for i in range(b-1))
    q=r.estimator.refit(r.data,frozen_folds=splits)
    print('original',k,b,q[CONTRAST].psi,[d.seed for d in q.repeats],[d.n_folds for d in given_splits(q)],list(_repeat_options(q)))
    original=LTMLE.refit
    def record(self,data,**kwargs):
        y=original(self,data,**kwargs)
        print('refit',list(kwargs),[d.folds.n_folds for d in y.repeats])
        return y
    with patch.object(LTMLE,'refit',record):
        x=simulated_confounding(q,CONTRAST,grid=ConfounderStrengthGrid(treatment=(0.,),outcome=(0.,1e-9)),random_state=3)
        print(x.refit_folds,x.complete,[c.estimate for c in x.cells])
        kw=dict(estimand=CONTRAST,tests=('random_common_cause',),n_replicates=2,random_state=3)
        print(planned_refits(q,**kw))
        print(q.diagnostics.refute(**kw).tests[0])
with Path(__file__).with_suffix('.txt').open('w',encoding='utf8',newline='\n') as out,contextlib.redirect_stdout(out):
 for k,b in [(1,1),(5,1),(5,3)]:
    try:run(k,b)
    except Exception:traceback.print_exc(file=out)
