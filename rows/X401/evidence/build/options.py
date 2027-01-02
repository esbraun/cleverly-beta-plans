"""Independent fixtures. Check supported combinations and record explicit refusals."""
import runpy,sys,warnings
from pathlib import Path
import cleverly
from cleverly import ReplicateDesign,CausalStudy,MSMProjection,LongitudinalTreatment
from cleverly.longitudinal.estimator import _refit_bound,_fitted_replay_matches
from cleverly.exceptions import CapabilityError
globals().update({k:v for k,v in runpy.run_path('tmle/tests/unit/test_msm_event_visits.py').items() if not k.startswith('_')})
warnings.simplefilter('ignore')
tree=sys.argv[1]
assert Path(cleverly.__file__).resolve().is_relative_to(Path(tree).resolve())
def setup(engine,kind):
    if kind.endswith('-boot'):
        d,args=setup(engine,kind[:-5])
        args.update(n_bootstrap=8)
        return d,args
    d=sample(6)
    opts={}
    args={'tilt':True,'options':opts}
    if kind=='ones':
        d.loc[d.A==1,'Y2']=1.
    if kind=='cause':
        d['C1']=0.
        d['C2']=1-d.Y1
        d['D2']=d.Y1
        args['outcome']={'C':['C1','C2'],'D':['Y1','D2']}
    if kind in ('cluster','joint','survey','survey-repeat'):
        d['g']=np.arange(len(d))%20
        opts['id']='g'
    if kind in ('weighted','joint','survey','survey-repeat'):
        d.wt=1+d.W
    if kind in ('missing','joint'):
        d['C1']=1.
        d['C2']=1.
        lost=(d.Y1==0)&(d.index%7==0)
        d.loc[lost,'C2']=0.
        d.loc[lost,'Y2']=np.nan
        opts['censoring']=['C1','C2']
        args['censoring_learner']=LogisticRegression()
    if kind in ('repeat','survey-repeat','joint'):
        args.update(folds=5,repeats=3)
    if kind.startswith('survey'):
        d['S']=d.g//10
        cols=tuple(f'jk{i}' for i in range(20))
        for i,col in enumerate(cols):
            d[col]=d.wt*np.where(d.S!=i//10,1.,(d.g!=i)*10/9)
        opts['replicates']=ReplicateDesign(columns=cols,type='JKn',strata='S')
    if kind in ('percentile','bca'):
        args.update(n_bootstrap=12,bootstrap_interval=kind,simultaneous=True)
    return d,args

def run(engine,kind):
    d,args=setup(engine,kind)
    r=fit(d,engine,**args)
    saved=loads(dumps(r))
    if kind=='plain':
        path=Path(f'saved-{tree}-{engine.__name__}.joblib')
        r.save(path)
        saved=cleverly.load(path)
    for name,item in r.estimates.items():
        x=saved.estimates[name]
        assert x.inference==item.inference and x.to_dict()==item.to_dict()
        if tree=='tmle':
            assert x._event_hits==item._event_hits
            if item._event_hits:
                assert not item.supplies_inference
                if r.bootstrap:
                    assert item.bootstrap.diagnostic and r.bootstrap.interval(name).diagnostic
                    assert r.simultaneous is None and r.bootstrap_band is None
    if tree=='tmle':
        assert any(x._event_hits for x in r.estimates.values())
    fresh=fit(d,engine,**(args|{'g_bounds':(.1,.9),'n_bootstrap':0,'bootstrap_interval':'percentile'}))
    for draw,other in zip(saved.repeats,fresh.repeats,strict=True):
        assert _fitted_replay_matches(saved,draw,_refit_bound(saved,draw,saved.config.g_bounds)), 'own bound'
        changed=_refit_bound(saved,draw,(.1,.9))
        for name,y in other.estimates.items():
            x=changed.estimates[name]
            assert x.psi==y.psi and x.inference==y.inference,(x.psi,y.psi,x.inference,y.inference)
            if tree=='tmle':assert x._event_hits==y._event_hits
    if kind=='plain':
        frame=r.diagnostics.truncation_curve([r.config.g_bounds,(.1,.9)])
        assert len(frame)==4
        with pytest.raises(CapabilityError): r.sensitivity.evalue()
        model=MSM(design=design,terms=('intercept','a'),design_kind='known')
        plans={'a':1,'b':0}
        if engine==IPSI:
            plans=[DynamicRegimen(k,(v,Incremental(2.))) for k,v in plans.items()]
        study=CausalStudy(d,design=LongitudinalTreatment(outcome=['Y1','Y2'],baseline=['W'],treatment='A' if engine==SDR else ['A','B']))
        narrow=study.identify(MSMProjection(model,regimens=plans,horizons=[2])).estimate(method=engine.__name__.lower(),outcome_learner=LogisticRegression(),pseudo_learner=LinearRegression(),treatment_learner=LogisticRegression(),cross_fit=False,random_state=17401631,simultaneous=False)
        assert narrow.estimates[A].inference==r.estimates[A].inference
        if tree=='tmle':assert narrow.estimates[A]._event_hits==r.estimates[A]._event_hits
    return [(x.psi,x.variance,x.plugin_interval) for x in r.estimates.values()]
for engine in [SDR,IPSI]:
    for kind in ('plain','weighted','cluster','missing','repeat','joint','survey','survey-repeat','cause','ones','percentile','bca','weighted-boot','cluster-boot','missing-boot','ones-boot','cause-boot'):
        try:
            print(engine.__name__,kind,run(engine,kind),flush=True)
        except Exception as exc:
            import traceback
            print(engine.__name__,kind,'ERROR',traceback.extract_tb(exc.__traceback__)[-1].lineno,type(exc).__name__,str(exc)[:220],flush=True)
