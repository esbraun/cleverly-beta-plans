from tests.unit.test_few_folds import _fit,_design_fit,_estimator,TMLE,random_partition
from cleverly.estimators.serialize import loads,dumps
import warnings,contextlib,traceback
from pathlib import Path
warnings.simplefilter('ignore')
def run(r):
    for q in (r,loads(dumps(r))):
        print('parent',len(q.repeats),q['ate'].support.label,q['ate'].support.row)
        for d in q.repeats:
            try:
                e=q.estimator.retarget(q.data,d.nuisance,estimands=['ate'],conditions=q.config.support_conditions)[0]['ate']
                print(d.folds.n_folds,e.psi,e.support.label,e.support.row)
            except Exception as e:print(type(e).__name__,str(e)[:110])
with Path(__file__).with_suffix('.txt').open('w',encoding='utf8',newline='\n') as out,contextlib.redirect_stdout(out):
    data=_design_fit(TMLE,5).single().data
    for b in (1,3):
        for k in (2,3,4,5):
            print('fold evaluation',b,k)
            try:run(_fit(TMLE,n_folds=k,repeats=b,cv_evaluation=True,targeting_scheme='fold'))
            except Exception as e:print(type(e).__name__,str(e)[:110])
        print('BRR',b)
        try:run(_estimator(TMLE,n_folds=5,repeats=b).fit(data).single())
        except Exception as e:print(type(e).__name__,str(e)[:140])
    print('mixed')
    r=_fit(TMLE,n_folds=5,repeats=3)
    run(r.estimator.refit(r.data,frozen_folds=tuple(random_partition(240,k,seed=k) for k in (2,4,5))))
