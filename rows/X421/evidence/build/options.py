"""Paired full-array checks. Only the training selection and owner grid are supplied."""
import warnings,numpy as np
from unittest.mock import patch
from contextlib import ExitStack
from check import sample,LogisticRegression
from sklearn.linear_model import LinearRegression
from cleverly.estimators import TMLE,_nuisance
from cleverly.estimators.serialize import dumps,loads
from cleverly.interventions import Shift
from cleverly.msm import MSM
from cleverly.longitudinal import LTMLE,SDR,sequential
from cleverly.learners import density as den,Folds
from cleverly.learners.pooled_hazard import PooledHazardLogistic
from cleverly.exceptions import CapabilityError,MethodConfigurationError,DataError
def oracle(learner,x,a,w,folds,**kw):
    train=np.flatnonzero(w>0)
    mask=np.zeros(len(a),bool)
    mask[train]=True
    if kw.get('fit_mask') is not None: mask &= kw['fit_mask']
    kw['fit_mask']=mask
    if kw.get('edges') is None:
        source=a[train]
        edges=den.bin_edges(source,kw.get('n_bins') or den.default_density_bins(len(source)))
        kw.update(edges=edges,occupied=np.histogram(source,bins=edges)[0]>0)
    return den.fit_conditional_density(learner,x,a,w,folds,**kw)
_,f=sample(38)
f['B']=.3*f.A+np.sin(np.arange(len(f)))+2
f['unit']=np.arange(len(f))//2
f['S']=(f.W>0).astype(int)
f.loc[f.wt==0,'unit']=np.arange(60)//2
pol=[Shift(0.,cap=None),Shift(.2,cap=4.)]
def run(kind,opt,manual):
    data=f.copy()
    lr=LogisticRegression(max_iter=1000)
    args=dict(outcome_learner=lr,treatment_learner=lr,random_state=42199173,simultaneous=False,density_bins=6)
    columns=dict(outcome='Y',weights='wt')
    if opt in ('cluster','repeat','boot'): columns.update(id='unit')
    if opt=='missing':
        data.loc[data.index%8==0,'Y']=np.nan
        data["seen"]=data.Y.notna().astype(int)
        columns.update(delta="seen")
        args.update(missingness_learner=lr)
    if opt=='strata': columns.update(strata=['S'])
    if opt=='repeat': args.update(n_folds=5,repeats=3)
    if opt=='boot': args.update(n_bootstrap=4)
    with ExitStack() as stack,warnings.catch_warnings(record=True) as w:
        warnings.simplefilter('always')
        if manual:
            for module in (_nuisance,sequential):
                stack.enter_context(patch.object(module,'fit_conditional_density',oracle))
        if kind in ('P','M'):
            route=dict(policies=pol,ratio='density') if kind=='P' else dict(msm=MSM.linear(doses=(1.,2.5,4.)))
            est=TMLE(**route,cross_fit=opt=='repeat',**args)
            z=est.fit(data,treatment='A',treatment_kind='continuous',covariates=['W','S'],**columns)
            if opt!='strata': z=z.single()
        else:
            if opt!='repeat':args.update(n_folds=1)
            est=(LTMLE if kind=='L' else SDR)(dict(zip(['natural','up'],pol)),reference='natural',pseudo_learner=LinearRegression(),ratio='density',**args)
            z=est.fit(data,treatment=['A','B'],baseline=['W','S'],time_varying=[[],[]],continuous_treatment=['A','B'],**columns)
        def sig(result):
            if not hasattr(result,'estimates'):
                return [(k,sig(result[k])) for k in result]
            return [(k,x.psi,x.plugin_std_error,x.plugin_interval,x.inference,x.support.label,x.influence_curve.tobytes(),repr(x.bootstrap)) for k,x in result.estimates.items()]
        recorded=sig(z)
        saved={key:loads(dumps(z[key])) for key in z} if opt=="strata" else loads(dumps(z))
        assert recorded==sig(saved)
        if kind=='P' and opt=='plain':
            keys=list(z.estimates)[:2]
            x,y=[u.contrast(lambda p:p[1]-p[0],keys) for u in (z,saved)]
            assert x.psi==y.psi and x.influence_curve.tobytes()==y.influence_curve.tobytes()
            z.diagnostics.support()
            z.validate()
        return recorded,[(q.category.__name__,str(q.message)) for q in w]
for k in 'PMLS':
    for opt in ['plain','cluster','repeat','boot']+(['strata','missing'] if k in 'PM' else []):
        def attempt(manual):
            try: return run(k,opt,manual)
            except (CapabilityError,MethodConfigurationError,DataError) as err: return type(err).__name__,str(err)
        a=attempt(False)
        b=attempt(True)
        assert a==b,(k,opt,str(a)[:125],str(b)[:125])
        print(k,opt,'exact' if isinstance(a[0],list) else str(a)[:155],flush=True)
for learner in [LogisticRegression(max_iter=1000),LogisticRegression(solver="liblinear",random_state=5),PooledHazardLogistic()]:
    def fit(n):
        g=np.arange(n)//2
        return den.fit_conditional_density(learner,f[['W']].to_numpy()[:n],f.A.to_numpy()[:n],f.wt.to_numpy()[:n],Folds(g%5,5),groups=g,n_bins=40)[0]
    a,b=fit(500),fit(560)
    assert a.edges.tobytes()==b.edges.tobytes()
    np.testing.assert_allclose(a.bin_probabilities,b.bin_probabilities[:500],rtol=0,atol=1e-12)
    print(type(learner).__name__,getattr(learner,'solver','table-free'),'matched')
