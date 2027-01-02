from check import fit, data, hand, names, np, R, TMLE, _ix, _lr
from cleverly.estimators import DRTMLE
from cleverly.estimators.serialize import loads,dumps
from sklearn.linear_model import LinearRegression
from tests.unit.test_policy_ratio_interval import _direct_gradient
from cleverly.exceptions import CapabilityError,DataError
import pandas as pd
d=data(3,0)[0]
for kind in ('constant','unseen','cvpar'):
    try:
        if kind=='cvpar': fit(d,3)
        elif kind=='constant': fit(d.assign(Y=d.Y*0))
        else: fit(d.assign(Y=d.Y.mask(d.A==1),R=d.R*(1-d.A)))
    except (CapabilityError,DataError) as exc:
        print(kind,type(exc).__name__)
    else: raise AssertionError(kind)
for c,w in [(0,0),(1,1)]:
    f=fit(d,c=c,w=w,n_bootstrap=4)
    v,_=f.estimator.retarget(f.data,f.nuisance,estimands=f.config.estimands)
    for g in ([.5,.5],[1,.1],[1,-1,.4]):
        a=hand(f,g)
        b=R.smooth_contrast(v,lambda x:x@g,names[:len(g)],n=f.n,cluster=f.data.cluster,gradient=lambda x:np.array(g))
        print('bootstrap retarget',c,w,g,a.std_error,b.std_error,a.bootstrap.diagnostic,a.bootstrap.hidden_variance)
        assert a.bootstrap.hidden_variance and a.bootstrap.diagnostic
        assert np.isclose(a._mar.gross,b._mar.gross,rtol=1e-7,atol=1e-11)
for cls,kw in [(TMLE,dict(targeting='one_step')),(DRTMLE,dict(reduced_outcome_learner=LinearRegression(),reduced_mechanism_residual_learner=LinearRegression()))]:
    f=cls(outcome_learner=_ix(),treatment_learner=_lr(),missingness_learner=_ix(),cross_fit=False,estimands=names[:2],random_state=1,simultaneous=False,**kw).fit(d,outcome='Y',treatment='A',covariates=['W'],delta='R').single()
    a=hand(f,[.5,.5])
    assert np.isclose(a._mar.gross,_direct_gradient([f[n]._record for n in names[:2]],[.5,.5]),rtol=1e-8,atol=1e-11)
    print(cls.__name__,a.std_error,a._added)
for r in (1,2,3):
    frame=pd.concat([d.assign(S=j,Z=d.Z+j*500) for j in (0,1)],ignore_index=True)
    f=TMLE(outcome_learner=_ix(),treatment_learner=_lr(),missingness_learner=_ix(),cross_fit=r>1,n_folds=5,repeats=r,random_state=1,simultaneous=False,estimands=('ey1','ey0')).fit(frame,outcome='Y',treatment='A',covariates=['W','S'],strata='S',delta='R',id='Z').single()
    keys=list(f.estimates)
    print('strata',r,keys)
    for j in (0,1):
        selected=[k for k in keys if f'S={j}' in k]
        if not selected: selected=[k for k in keys if f'S={j}.' in k]
        assert len(selected)==2
        for obj in (f,loads(dumps(f))):
            e=obj.contrast(lambda x:x.mean(),selected)
            print(j,e.inference,e._added,e._split_added)
            assert e._added or e._split_added
