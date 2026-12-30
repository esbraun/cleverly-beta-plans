from pathlib import Path
import warnings,cleverly
import numpy as np
from cleverly.inference.bootstrap import run_bootstrap,run_index_bootstrap
from cleverly.estimators.serialize import dumps,loads
from tests.unit.test_weightless_fold import fit,frame,N
assert Path(cleverly.__file__).is_relative_to(Path.cwd()/'src')
warnings.simplefilter('ignore')
for scheme in ('pooled','fold'):
    for case in ('all','part','rescue','mixed'):
        d=frame(np.arange(40)).assign(wt=0.)
        cv=True
        target=('ate',)
        count=60
        if case=='all':
            d.loc[[6,12,62,76,88,94,96,182,197,215,243,258],'wt']=1.
            count=30
            target=('ey_obs',)
        if case=='part':
            d.loc[np.random.default_rng(5).choice(N,26,replace=False),'wt']=1.
        if case in ('mixed','rescue'):
            from tests.unit.test_weightless_fold import paired_sample,LABELS
            d,rng=paired_sample()
            if case=='mixed':
                count=30
                target=('att',)
                d['wt']=0.
                d.loc[[rng.choice(np.flatnonzero(2*LABELS+d.A.to_numpy()==cell)) for cell in range(10)],'wt']=1.
            else:
                cv=False
                target=('att','atc')
                d['wt']=(np.arange(N)<24)*1.
        b=fit(d,*target,cv_evaluation=cv,n_folds=10 if case=='all' else 5,
              g_bounds=(.05,.95),targeting_scheme=scheme,n_bootstrap=count)
        saved=loads(dumps(b))
        def refit(sample):
            return saved.estimator._bootstrap_point_estimates(sample,None,target)
        kw=dict(n_replicates=count,random_state=0,_targets=tuple(b.estimates))
        q=b.bootstrap
        for r in (saved.bootstrap,run_bootstrap(saved.data,refit,**kw),
                  run_index_bootstrap(saved.data,lambda ix: refit(saved.data.subset(ix)),**kw)):
            assert (q.n_failed,q.n_weightless,q.withheld_reason)==(r.n_failed,r.n_weightless,r.withheld_reason)
            for k in q.draws:
                np.testing.assert_array_equal(q.draws[k],r.draws[k])
                np.testing.assert_array_equal(q.interval(k).ci,r.interval(k).ci)
        print(scheme,case,q.n_failed,q.n_weightless,len(next(iter(q.draws.values()))))
print('all matched')
