"""Realized input checks on first fits and on second paths, with unsupported inputs recorded."""
from pathlib import Path
from itertools import product
import numpy as np
import cleverly,warnings
from cleverly.estimators import TMLE,CTMLE
from cleverly.estimators.serialize import dumps,loads
from cleverly.inference.bootstrap import run_index_bootstrap,run_bootstrap
from cleverly.interventions.learned import LearnedRule
from sklearn.linear_model import LinearRegression
from sklearn.dummy import DummyClassifier
from tests.unit.test_projection_fold_rank import frame,N,FOLDS
assert Path(cleverly.__file__).is_relative_to(Path.cwd()/'src')
warnings.simplefilter('ignore')
def reason(exc):
    return type(exc).__name__+' '+str(exc)[:52]
def check(call):
    try:
        b=call()
        return 'ok' if not hasattr(b,'n_weightless') else f'{b.n_failed}/{b.n_weightless}'
    except Exception as exc:return reason(exc)
print('Bootstrap columns show failed/weightless counts in 6 draws.')
for design,weighted in product(('rows','strata','clusters','missing'),(False,True)):
    d=frame(np.arange(40))
    cols=dict(outcome='Y',treatment='A',covariates=['V','W'])
    base=dict(outcome_learner=LinearRegression(),treatment_learner=DummyClassifier(),
              random_state=0,n_folds=5,n_jobs=1,simultaneous=False,q_bounds=(0.,20.),g_bounds=(.05,.95))
    if design=='clusters':
        d['id']=np.arange(N)
        cols['id']='id'
    if design=='strata':
        d['S']=np.arange(N)%2
        cols.update(strata='S',covariates=['V','W','S'])
    if design=='missing':
        d.loc[::7,'Y']=np.nan
        d['D']=d.Y.notna().astype(int)
        cols['delta']='D'
        base['missingness_learner']=DummyClassifier()
    if weighted:
        d['wt']=1.
        cols['weights']='wt'
    for target,cv,scheme in [('ate',True,'pooled'),('att',True,'pooled'),('atc',False,'fold'),('ate',False,'fold'),('ey_learned_rule',False,'pooled'),('selector',False,'pooled')]:
        opts=dict(base,estimands=('ate' if target=='selector' else target,),cv_evaluation=cv,targeting_scheme=scheme)
        if target=='ey_learned_rule': opts['learned_rule']=LearnedRule()
        cls=CTMLE if target=='selector' else TMLE
        if cls==CTMLE:opts['selection_folds']=5
        print(design,weighted,target,scheme,end=' ')
        def fit(z,**kwargs):
            b=cls(**opts,**kwargs).fit(z,**cols)
            return b.single() if hasattr(b,'single') else b
        try:
            b=fit(d)
        except Exception as exc:
            print('initial',reason(exc))
            continue
        saved=loads(dumps(b))
        ix=next(iter(b.nuisance.folds))[1]
        w=np.ones(N)
        w[ix]=(d.A.to_numpy()[ix] if target in ('att','atc') else 0.)
        z=d.copy()
        if weighted:z['wt']=w
        elif target in ('att','atc'):z.loc[ix,'A']=1.
        print('first',check(lambda:fit(z)),'attached',check(lambda:fit(d,n_bootstrap=6).bootstrap))
        def replay(r):
            return r.estimator.retarget(r.data.with_weights(w,estimated=False),r.nuisance,estimands=opts['estimands'])
        normal=check(lambda:replay(b))
        assert normal==check(lambda:replay(saved))
        print(' replay',normal)
        if target=='ey_learned_rule':continue
        data=b.data
        if weighted and design=='rows':
            w=np.zeros(N)
            w[np.random.default_rng(5).choice(N,26,replace=False)]=1
            data=data.with_weights(w,estimated=False)
        def refit(sample):
            return b.estimator._bootstrap_point_estimates(sample,None,opts['estimands'])
        kw=dict(n_replicates=6,random_state=0,_targets=tuple(b.estimates))
        def direct():return run_bootstrap(data,refit,**kw)
        def indexed():return run_index_bootstrap(data,lambda index:refit(data.subset(index)),**kw)
        print(' refits',check(direct),'index',check(indexed))
        if design!='clusters' and '/' in check(direct):
            a,c=direct(),indexed()
            assert (a.n_failed,a.n_weightless)==(c.n_failed,c.n_weightless)
            for name in a.draws:np.testing.assert_array_equal(a.draws[name],c.draws[name])
print('done')
