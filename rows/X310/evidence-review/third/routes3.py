from pathlib import Path
import warnings,traceback
from tests.unit.test_few_folds import _fit,TMLE,ESTIMATORS,SplitPlan,random_partition,_structural
from cleverly.estimators.serialize import load
from cleverly.exceptions import MethodConfigurationError
from cleverly.learners.crossfit import given_splits
from cleverly.validation import planned_refits
from tests.unit.test_simulated_confounding_longitudinal import _ltmle,_panel,COLUMNS,CONTRAST,ConfounderStrengthGrid,simulated_confounding
from tests.studies import two_fold_laws as law,two_fold
warnings.simplefilter('ignore')
base=Path(__file__).parent
def probe():
 for k in [2,3,4,5,10]:
    r=_fit(TMLE,n_folds=k,repeats=3)
    splits=tuple(d.folds for d in r.repeats)
    f=r.estimator.refit(r.data,frozen_folds=splits)
    for t in [r,f]:
        t.save(base/'draw.bin')
        for a in [t,load(base/'draw.bin')]:
            rows=[]
            for d in a.repeats:
                for target,bound in [('ate',None),('ate',(.2,.8)),('rr',None),('rr',(.2,.8))]:
                    try:e=a.estimator.retarget(a.data,d.nuisance,estimands=[target],g_bounds=bound)[0][target]
                    except MethodConfigurationError as err:
                        assert k<5 and f'one split of {k}' in str(err)
                        rows.append('refused')
                    else:
                        assert k>=5 and e.support.row!='T05.binary'
                        rows.append(e.support.row)
            print(k,t is f,a is t,len(rows),set(rows),a.estimator.repeats)
    plan=SplitPlan.from_folds(splits)
    a=_fit(TMLE,n_folds=k,repeats=3,split_plan=plan)
    print('plan',k,a.diagnostics.learners(checks=('overfit_gap',),random_state=0)['overfit_gap'].reading)
    try:print('plan retarget',a.estimator.retarget(a.data,a.nuisance,estimands=['ate'])[0]['ate'].support.row)
    except MethodConfigurationError:assert k<5
def records():
 for kind in ESTIMATORS:
    for k in [2,3,4,5]:
        r=_fit(kind,n_folds=k,repeats=3)
        d=r.repeats[0]
        e=next(iter(d.estimates.values()))
        print(kind.__name__,k,e.support.label,e.support.row,hasattr(d,'summary'),hasattr(e,'summary'),str(e)[:450])
        if k==2:print('record',str(d)[:200],str(r.summary())[:450])
 for k in (2,3,4,5):
    c=_structural(n_folds=k,repeats=11).check_model()
    print('check',k,c.ltmle is None,c.n_splits,c.pvalue,c.nonparametric)
def node():
 cell=law.CELLS['blip:cs']
 sample=law.draw(cell.law,two_fold.seed('gated','blip:cs',0))
 r=law.fit(cell,sample.frame,2,two_fold.seed('gated','blip:cs',0,2,0))
 for t in [1,2]:
    a=r.node_fit(t)
    print('node',t,[(e.support.label,e.ci) for e in a.estimates.values()])
    print(a.summary())
def long(seed):
 m=_ltmle(n_folds=2,repeats=3,q_bounds=(-10.,10.))
 m.random_state=seed
 r=m.fit(_panel(seed=0),**COLUMNS)
 f=tuple(random_partition(400,2,seed=i+17) for i in range(3))
 q=r.estimator.refit(r.data,frozen_folds=f)
 q.save(base/'long.bin')
 for a in (q,load(base/'long.bin')):
    print('long',seed,a is q,[d.seed for d in a.repeats],given_splits(a) is not None)
    print('plan',planned_refits(a,estimand=CONTRAST,tests=('random_common_cause',),n_replicates=2,random_state=3))
    for s in (3,4):
        x=simulated_confounding(a,CONTRAST,grid=ConfounderStrengthGrid(treatment=(0.,),outcome=(0.,1e-9)),random_state=s)
        print('grid',s,x.refit_folds,x.complete,[c.estimate for c in x.cells])
with (base/'routes3.txt').open('w',encoding='utf8',newline='\n',buffering=1) as out:
 import contextlib
 with contextlib.redirect_stdout(out):
    for fn in (probe,lambda:long(3),lambda:long(None),node,records):
        try:fn()
        except Exception:traceback.print_exc(file=out)
