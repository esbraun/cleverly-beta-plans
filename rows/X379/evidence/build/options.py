"""Factor, retarget, persistence and withholding controls."""
from dataclasses import replace
from unittest.mock import patch
import warnings
import numpy as np
from scipy.special import expit
from cleverly.estimators import CTMLE,_oat_stack as st
from cleverly.estimators.ctmle import _fit_per_arm_factors
from cleverly.estimators.serialize import dumps,loads
from cleverly.exceptions import DataError,CapabilityError,DataWarning
from cleverly.learners import parametric as p
from tests.unit.test_oat_per_arm_support import _prepared,_frame,_options
from sklearn.linear_model import LogisticRegression
from visible import frame
warnings.simplefilter('ignore')
M=p.ParametricMechanism
settings=dict(strategy='oat',q_bounds=(0.,1.),outcome_learner=p.ParametricOutcome(),
    treatment_learner=M(),cross_fit=True,n_folds=5,repeats=3,simultaneous=False,
    estimands=('ey0','ey1','ate'),random_state=0)
values={}
for kind in ('weights','cluster','unit','one','ordinary'):
    d=frame(-9,.1,0)
    roles={}
    h=1000 if kind=='unit' else 1
    if kind=='weights':
        d['wt']=np.linspace(.4,1.6,len(d))
        roles['weights']='wt'
    if kind=='cluster':
        d['cl']=np.repeat(np.arange(100),4)
        roles['id']='cl'
    if kind=='one': d.Y=.2
    d.Y*=h
    estimator=CTMLE(**(settings|dict(q_bounds=(0.,float(h)))))
    try:
        result=estimator.fit(d,outcome='Y',treatment='A',covariates=['X'],**roles).single()
    except (DataError,CapabilityError) as e:
        assert kind in ('one','cluster')
        print(kind,type(e).__name__,str(e)[:70])
        continue
    assert kind not in ('one','cluster')
    saved=loads(dumps(result))
    assert saved['ate'].ci==result['ate'].ci
    values[kind]=saved['ate'].psi/h
    for i in range(3):
        before,after=[st.fitted_stack(r,i) for r in (result,saved)]
        assert after.targeted_mismatch<=1e-10 and after.problem.retry is not None
        assert before.theta.tobytes()==after.theta.tobytes()
        assert before.problem.retry==after.problem.retry
    print(kind,values[kind],result['ate'].inference)
assert abs(values['unit']-values['ordinary'])<1e-15

est=CTMLE(**_options())
d=_frame().assign(S=np.arange(1500)%2,D=(np.arange(1500)%14!=0).astype(int))
d.loc[d.D==0,'Y']=np.nan
data=_prepared(est,d,strata=['S'],covariates=['W1','W2','W3','S'],delta='D')
generated=np.column_stack([expit(-9+.1*d.W1),expit(-7+.1*d.W2)])
seen=[]
fit=M.fit
def spy(self,*args,**kw):
    f=fit(self,*args,**kw)
    seen.append((len(args[0]),f.diagnostics_.retry))
    return f
with patch.object(M,'fit',spy):
    rows=np.arange(data.n)
    odd=rows[1::2]
    factors,_=_fit_per_arm_factors(data,generated,M(),rows,odd)
    assert len(seen)==2 and np.all(factors['outcome_observation']==1)
    try: _fit_per_arm_factors(data,generated,M(),rows[::2],odd)
    except ValueError as err: assert 'no trainable row' in str(err)
    else: raise AssertionError
    factors,_=_fit_per_arm_factors(data,generated,M(),rows,rows)
    assert len(seen)==8 and all(r is not None for n,r in seen)
print('empty, constant, mixed factors',len(seen))

original=p.logistic_newton
switch=False
def force(*args,**kw):
    global switch
    if kw['label']=='ParametricMechanism':
        switch=not switch
        if switch: raise np.linalg.LinAlgError
    return original(*args,**kw)
with patch.object(p,'logistic_newton',force):
    for options in [dict(),dict(cross_fit=True,n_folds=5,repeats=3)]:
        est=CTMLE(**_options(missingness_learner=LogisticRegression(),**options))
        r=est.fit(data).single()
        assert loads(dumps(r))['ate'].psi==r['ate'].psi
        print('strata missing',len(r.repeats),r['ate'].inference)
    est=CTMLE(**_options())
    data=_prepared(est)
    r=est.fit(data).single()
    assert r.nuisance.diagnostics['stack'].retry is not None
    def status(nuisance,**opts):
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter('always')
            out,_=est.retarget(data,nuisance,estimands=('ey0','ey1','ate'),**opts)
            states=[out[x].inference for x in ('ey0','ey1','ate')]
            print(states,[v.category.__name__ for v in w])
            return states
    ok,fail='influence_curve','stack_failure_plugin'
    assert status(r.nuisance)==[ok]*3
    assert status(r.nuisance,g_bounds=(.2,.8))==[fail]*3
    assert status(replace(r.nuisance,diagnostics={}))==[fail]*3
    real=st._arm_failure
    with patch.object(st,'_arm_failure',lambda a,b,j:'forced' if j==1 else real(a,b,j)):
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter('always')
            failed=est.fit(data).single()
            assert any(issubclass(v.category,DataWarning) for v in w)
        assert failed['ey0'].inference==ok
        assert all(failed[n].inference==fail for n in ('ey1','ate','rr','or'))
    assert len(st.stack_report(replace(st.fitted_stack(r),converged=False),(0.,1.)).failures)==2
print('one block, contrasts, warning and unconverged passed')
from tests.studies.oat_per_arm_laws import THREE_ARM_ACTIVE
with patch.object(p,'logistic_newton',force):
    tri=THREE_ARM_ACTIVE.sample(1500,71)[0].assign(wt=np.linspace(.4,1.6,1500))
    est=CTMLE(**_options(cross_fit=True,n_folds=5,repeats=3,estimands=('ey','ate'),
        outcome_learner=p.ParametricOutcome(arm_columns=2)))
    r=est.fit(tri,outcome='Y',treatment='A',covariates=['W1','W2','W3'],weights='wt').single()
    saved=loads(dumps(r))
    for i in range(3):
        stack=st.fitted_stack(saved,i)
        assert stack.targeted_mismatch<=1e-10 and len(stack.problem.retry)==3
        assert stack.theta.tobytes()==st.fitted_stack(r,i).theta.tobytes()
    print('three arms weighted replay')
    d['wt']=np.linspace(.4,1.6,1500)
    est=CTMLE(**_options(cross_fit=True,n_folds=5,estimands=('ate',),
        n_bootstrap=10,n_jobs=1,missingness_learner=LogisticRegression()))
    data=_prepared(est,d,strata=['S'],covariates=['W1','W2','W3','S'],delta='D',weights='wt')
    r=est.fit(data).single()
    saved=loads(dumps(r))
    assert np.array_equal(r.bootstrap.draws['ate'],saved.bootstrap.draws['ate'])
    again,_=est.retarget(data,saved.nuisance,estimands=('ate',))
    print('weighted strata missing bootstrap',r.bootstrap.n_failed,again['ate'].inference)
