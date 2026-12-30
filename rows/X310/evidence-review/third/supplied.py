from pathlib import Path
import warnings,copy,contextlib
from tests.unit.test_few_folds import _fit,TMLE,SplitPlan,random_partition
from cleverly.estimators.serialize import dumps,loads
warnings.simplefilter('ignore')
def label(e):return e.support.label,e.support.row,e.psi,e.std_error
with Path(__file__).with_suffix('.txt').open('w',encoding='utf8',newline='\n') as out,contextlib.redirect_stdout(out):
 for k in (5,10):
    splits=[random_partition(240,k,seed=i+8) for i in range(3)]
    r=_fit(TMLE,n_folds=k,repeats=3,split_plan=SplitPlan.from_folds(splits))
    print('parent',k,label(r['ate']),r['ate'].support.reason[:230])
    for i,d in enumerate(r.repeats):
        plan=SplitPlan.from_folds([splits[i]])
        single=_fit(TMLE,n_folds=k,repeats=1,split_plan=plan)
        print('single',i,label(single['ate']),single['ate'].support.reason[:220])
        for q in [r,loads(dumps(r))]:
            draw=q.repeats[i]
            opts=dict(estimands=['ate'],conditions=q.config.support_conditions)
            print('actual',q is r,label(q.estimator.retarget(q.data,draw.nuisance,**opts)[0]['ate']))
            m=copy.copy(q.estimator)
            m.repeats,m.split_plan=1,plan
            m._frozen_folds,m._frozen_seeds=(draw.folds,),None
            print('with plan',label(m.retarget(q.data,draw.nuisance,**opts)[0]['ate']))
            print('single retarget',label(single.estimator.retarget(single.data,single.nuisance,**opts)[0]['ate']))
    print('record',r.repeats[0].estimates['ate'].summary(detail='full'))
 print(_fit(TMLE,n_folds=5,repeats=3).repeats[0].estimates['ate'].summary(detail='full'))
