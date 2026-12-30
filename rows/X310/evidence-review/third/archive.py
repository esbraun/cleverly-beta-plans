from pathlib import Path
exec(Path(__file__).with_name('compare.py').read_text().split('def bits')[0])
from cleverly.learners.crossfit import random_partition
with (base/('archive-'+mode+'.txt')).open('w',encoding='utf8',newline='\n',buffering=1) as out,contextlib.redirect_stdout(out):
 for k,b in [(5,1),(2,3)]:
    for given in (False,True):
        path=base/f'archive-{k}-{given}.bin'
        if mode=='old':
            r=_ltmle(n_folds=k,repeats=b,q_bounds=(-10.,10.)).fit(_panel(seed=0),**COLUMNS)
            if given:r=r.estimator.refit(r.data,frozen_folds=tuple(random_partition(400,k,seed=17+i) for i in range(b)))
            r.save(path)
        r=load(path)
        print(k,given,[d.seed for d in r.repeats],getattr(r.estimator,'_ran_given_folds',None),[getattr(d.folds,'origin',None) for d in r.repeats])
        x=simulated_confounding(r,CONTRAST,grid=ConfounderStrengthGrid(treatment=(0.,),outcome=(0.,1e-9)),random_state=3)
        print(x.refit_folds,x.complete,[c.estimate for c in x.cells],str(x.cells[-1].failure)[:150])
        try:print(planned_refits(r,estimand=CONTRAST,tests=('random_common_cause',),n_replicates=2,random_state=3))
        except Exception as e:print(str(e)[:140])
    path=base/f'point-{k}.bin'
    if mode=='old':_fit(TMLE,n_folds=k,repeats=b).save(path)
    r=load(path)
    for d in r.repeats:
        try:print('point',r.estimator.retarget(r.data,d.nuisance,estimands=['ate'])[0]['ate'])
        except Exception as e:print('point',str(e)[:80])
